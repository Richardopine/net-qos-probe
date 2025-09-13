#!/usr/bin/env python3
"""
UDP/TCP Client Implementation for Network QoS Testing
"""

import socket
import time
import threading
import statistics
import struct
import random
import string
import os
import matplotlib.pyplot as plt
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box


class QoSClient:
    def __init__(self, server_host, server_port, protocol, duration, packet_size, rate_pps):
        self.server_host = server_host
        self.server_port = server_port
        self.protocol = protocol
        self.duration = duration
        self.packet_size = packet_size
        self.rate_pps = rate_pps
        
        # Statistics
        self.stats = {
            'packets_sent': 0,
            'packets_received': 0,
            'rtt_times': [],
            'rtt_timestamps': [],  # Store timestamps for plotting
            'start_time': None,
            'end_time': None,
            'sequence_numbers': set(),
            'received_sequences': set()
        }
        
        self.running = False
        self.socket = None
    
    def start(self):
        """Start the QoS test"""
        print(f"Starting {self.protocol.upper()} QoS test...")
        print(f"Server: {self.server_host}:{self.server_port}")
        print(f"Duration: {self.duration} seconds")
        print(f"Packet size: {self.packet_size} bytes")
        print(f"Rate: {self.rate_pps} packets/second")
        print("-" * 50)
        
        try:
            if self.protocol == 'udp':
                self._run_udp_test()
            else:  # TCP
                self._run_tcp_test()
        except Exception as e:
            print(f"Error during test: {e}")
        finally:
            self._print_statistics()
    
    def _run_udp_test(self):
        """Run UDP QoS test"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.settimeout(1.0)  # 1 second timeout for receiving
        
        self.running = True
        self.stats['start_time'] = time.time()
        
        # Start receiver thread
        receiver_thread = threading.Thread(target=self._udp_receiver)
        receiver_thread.daemon = True
        receiver_thread.start()
        
        # Send packets
        self._udp_sender()
        
        self.running = False
        self.stats['end_time'] = time.time()
        self.socket.close()
    
    def _run_tcp_test(self):
        """Run TCP QoS test"""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.settimeout(5.0)
        
        try:
            self.socket.connect((self.server_host, self.server_port))
            print(f"Connected to {self.server_host}:{self.server_port}")
        except Exception as e:
            print(f"Failed to connect to server: {e}")
            return
        
        self.running = True
        self.stats['start_time'] = time.time()
        
        # Start receiver thread
        receiver_thread = threading.Thread(target=self._tcp_receiver)
        receiver_thread.daemon = True
        receiver_thread.start()
        
        # Send packets
        self._tcp_sender()
        
        self.running = False
        self.stats['end_time'] = time.time()
        self.socket.close()
    
    def _udp_sender(self):
        """Send UDP packets at specified rate"""
        interval = 1.0 / self.rate_pps
        end_time = self.stats['start_time'] + self.duration
        
        while self.running and time.time() < end_time:
            packet = self._create_packet()
            send_time = time.time()
            
            try:
                self.socket.sendto(packet, (self.server_host, self.server_port))
                self.stats['packets_sent'] += 1
                
                # Store send time for RTT calculation
                sequence = struct.unpack('!I', packet[:4])[0]
                self.stats['sequence_numbers'].add((sequence, send_time))
                
            except Exception as e:
                print(f"Error sending packet: {e}")
            
            # Rate limiting
            elapsed = time.time() - send_time
            sleep_time = max(0, interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)
    
    def _tcp_sender(self):
        """Send TCP packets at specified rate"""
        interval = 1.0 / self.rate_pps
        end_time = self.stats['start_time'] + self.duration
        
        while self.running and time.time() < end_time:
            packet = self._create_packet()
            send_time = time.time()
            
            try:
                self.socket.send(packet)
                self.stats['packets_sent'] += 1
                
                # Store send time for RTT calculation
                sequence = struct.unpack('!I', packet[:4])[0]
                self.stats['sequence_numbers'].add((sequence, send_time))
                
            except Exception as e:
                print(f"Error sending packet: {e}")
                break
            
            # Rate limiting
            elapsed = time.time() - send_time
            sleep_time = max(0, interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)
    
    def _udp_receiver(self):
        """Receive UDP packets and calculate RTT"""
        while self.running:
            try:
                data, _ = self.socket.recvfrom(4096)
                if data:
                    self._process_received_packet(data)
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print(f"Error receiving UDP packet: {e}")
    
    def _tcp_receiver(self):
        """Receive TCP packets and calculate RTT"""
        while self.running:
            try:
                data = self.socket.recv(4096)
                if not data:
                    break
                self._process_received_packet(data)
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print(f"Error receiving TCP packet: {e}")
    
    def _process_received_packet(self, data):
        """Process received packet and calculate RTT"""
        if len(data) < 4:
            return
        
        try:
            sequence = struct.unpack('!I', data[:4])[0]
            receive_time = time.time()
            
            self.stats['packets_received'] += 1
            self.stats['received_sequences'].add(sequence)
            
            # Find matching send time
            for seq, send_time in self.stats['sequence_numbers']:
                if seq == sequence:
                    rtt = (receive_time - send_time) * 1000  # Convert to milliseconds
                    self.stats['rtt_times'].append(rtt)
                    self.stats['rtt_timestamps'].append(receive_time)
                    break
                    
        except struct.error:
            pass
    
    def _create_packet(self):
        """Create a test packet with sequence number and timestamp"""
        # 4 bytes sequence number + 8 bytes timestamp + payload
        sequence = self.stats['packets_sent']
        timestamp = time.time()
        
        # Pack sequence number and timestamp
        header = struct.pack('!I', sequence)  # 4 bytes sequence
        header += struct.pack('!d', timestamp)  # 8 bytes timestamp
        
        # Generate random payload to fill remaining packet size
        payload_size = self.packet_size - len(header)
        if payload_size > 0:
            payload = ''.join(random.choices(string.ascii_letters + string.digits, k=payload_size))
            payload = payload.encode('utf-8')
        else:
            payload = b''
        
        return header + payload
    
    def _calculate_statistics(self):
        """Calculate all test statistics"""
        packets_sent = self.stats['packets_sent']
        packets_received = self.stats['packets_received']
        
        # Calculate packet loss
        packet_loss = 0
        if packets_sent > 0:
            packet_loss = ((packets_sent - packets_received) / packets_sent) * 100
        
        # Calculate RTT statistics
        avg_rtt = min_rtt = max_rtt = jitter = 0
        if self.stats['rtt_times']:
            rtt_times = self.stats['rtt_times']
            avg_rtt = statistics.mean(rtt_times)
            min_rtt = min(rtt_times)
            max_rtt = max(rtt_times)
            
            if len(rtt_times) > 1:
                jitter = statistics.stdev(rtt_times)
        
        # Calculate throughput
        throughput = 0
        if self.stats['start_time'] and self.stats['end_time']:
            duration = self.stats['end_time'] - self.stats['start_time']
            if duration > 0:
                throughput = (packets_received * self.packet_size * 8) / duration / 1000
        
        return {
            'packets_sent': packets_sent,
            'packets_received': packets_received,
            'packet_loss': packet_loss,
            'avg_rtt': avg_rtt,
            'min_rtt': min_rtt,
            'max_rtt': max_rtt,
            'jitter': jitter,
            'throughput': throughput
        }
    
    def _get_color_style(self, value, thresholds):
        """Get color style based on value and thresholds"""
        if value >= thresholds['red']:
            return "red"
        elif value >= thresholds['yellow']:
            return "yellow"
        else:
            return "green"
    
    def _create_statistics_table(self, stats):
        """Create the main statistics table"""
        table = Table(title="QoS Test Results", box=box.ROUNDED)
        table.add_column("Metric", style="cyan", no_wrap=True)
        table.add_column("Value", style="white", justify="right")
        table.add_column("Unit", style="dim", no_wrap=True)
        
        # Add basic statistics
        table.add_row("Sent", f"{stats['packets_sent']:,}", "packets", style="green")
        table.add_row("Received", f"{stats['packets_received']:,}", "packets", style="green")
        
        # Add packet loss with color coding
        loss_style = self._get_color_style(stats['packet_loss'], {'yellow': 1, 'red': 5})
        table.add_row("Loss%", f"{stats['packet_loss']:.2f}", "%", style=loss_style)
        
        # Add RTT with color coding
        rtt_style = self._get_color_style(stats['avg_rtt'], {'yellow': 50, 'red': 100})
        table.add_row("Avg RTT", f"{stats['avg_rtt']:.2f}", "ms", style=rtt_style)
        
        # Add jitter with color coding
        jitter_style = self._get_color_style(stats['jitter'], {'yellow': 10, 'red': 25})
        table.add_row("Jitter", f"{stats['jitter']:.2f}", "ms", style=jitter_style)
        
        # Add throughput with color coding
        throughput_style = self._get_color_style(stats['throughput'], {'yellow': 100, 'red': 1000})
        table.add_row("Throughput", f"{stats['throughput']:.2f}", "kbps", style=throughput_style)
        
        # Add additional RTT details if available
        if self.stats['rtt_times']:
            table.add_row("Min RTT", f"{stats['min_rtt']:.2f}", "ms", style="dim")
            table.add_row("Max RTT", f"{stats['max_rtt']:.2f}", "ms", style="dim")
        
        return table
    
    def _create_summary_panel(self, stats):
        """Create the summary panel"""
        if stats['packets_sent'] > 0:
            success_rate = (stats['packets_received'] / stats['packets_sent']) * 100
            summary_text = f"Test completed: {success_rate:.1f}% success rate"
            
            if self.stats['start_time'] and self.stats['end_time']:
                duration = self.stats['end_time'] - self.stats['start_time']
                summary_text += f" over {duration:.1f}s"
            
            summary_style = self._get_color_style(100 - success_rate, {'yellow': 5, 'red': 10})
            return Panel(summary_text, title="Summary", style=summary_style)
        else:
            return Panel("No packets were sent", title="Summary", style="red")
    
    def _plot_rtt_data(self):
        """Plot RTT data as a line chart and save to results/latency.png"""
        if not self.stats['rtt_times'] or len(self.stats['rtt_times']) < 2:
            return
        
        # Ensure results directory exists
        os.makedirs('results', exist_ok=True)
        
        # Create figure and axis
        plt.figure(figsize=(12, 6))
        
        # Calculate relative timestamps (seconds from start)
        if self.stats['start_time']:
            relative_timestamps = [(ts - self.stats['start_time']) for ts in self.stats['rtt_timestamps']]
        else:
            relative_timestamps = list(range(len(self.stats['rtt_times'])))
        
        # Plot RTT data
        plt.plot(relative_timestamps, self.stats['rtt_times'], 'b-', linewidth=1, alpha=0.7, label='RTT')
        
        # Add average line
        avg_rtt = statistics.mean(self.stats['rtt_times'])
        plt.axhline(y=avg_rtt, color='r', linestyle='--', alpha=0.8, label=f'Average: {avg_rtt:.2f}ms')
        
        # Customize plot
        plt.xlabel('Time (seconds)')
        plt.ylabel('RTT (milliseconds)')
        plt.title(f'Network Latency Over Time - {self.protocol.upper()} Protocol')
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        # Add statistics text box
        stats_text = f"""Statistics:
Packets: {len(self.stats['rtt_times'])}
Min: {min(self.stats['rtt_times']):.2f}ms
Max: {max(self.stats['rtt_times']):.2f}ms
Avg: {avg_rtt:.2f}ms
Jitter: {statistics.stdev(self.stats['rtt_times']) if len(self.stats['rtt_times']) > 1 else 0:.2f}ms"""
        
        plt.text(0.02, 0.98, stats_text, transform=plt.gca().transAxes, 
                verticalalignment='top', bbox={'boxstyle': 'round', 'facecolor': 'wheat', 'alpha': 0.8})
        
        # Adjust layout and save
        plt.tight_layout()
        plt.savefig('results/latency.png', dpi=300, bbox_inches='tight')
        plt.close()  # Close the figure to free memory
    
    def _print_statistics(self):
        """Print test statistics using rich table"""
        console = Console()
        stats = self._calculate_statistics()
        
        # Create and display table
        table = self._create_statistics_table(stats)
        console.print()
        console.print(table)
        
        # Create and display summary panel
        summary_panel = self._create_summary_panel(stats)
        console.print(summary_panel)
        
        # Plot RTT data if available
        if self.stats['rtt_times']:
            try:
                self._plot_rtt_data()
                console.print("\n[green]RTT plot saved to: results/latency.png[/green]")
            except Exception as e:
                console.print(f"[red]Error creating RTT plot: {e}[/red]")


def start_client(server_host, server_port, protocol, duration, packet_size, rate_pps):
    """Start the QoS client with given parameters"""
    client = QoSClient(server_host, server_port, protocol, duration, packet_size, rate_pps)
    client.start()

