#!/usr/bin/env python3
"""
UDP/TCP Echo Server Implementation
"""

import socket
import threading
import time
import signal
import sys


class EchoServer:
    def __init__(self, host, port, protocol):
        self.host = host
        self.port = port
        self.protocol = protocol
        self.running = False
        self.server_socket = None
        self.stats = {
            'packets_received': 0,
            'packets_sent': 0,
            'start_time': None
        }
    
    def start(self):
        """Start the echo server"""
        try:
            if self.protocol == 'udp':
                self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                self.server_socket.bind((self.host, self.port))
                print(f"UDP Echo Server started on {self.host}:{self.port}")
                self._run_udp_server()
            else:  # TCP
                self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                self.server_socket.bind((self.host, self.port))
                self.server_socket.listen(5)
                print(f"TCP Echo Server started on {self.host}:{self.port}")
                self._run_tcp_server()
        except Exception as e:
            print(f"Error starting server: {e}")
            sys.exit(1)
    
    def _run_udp_server(self):
        """Run UDP echo server"""
        self.running = True
        self.stats['start_time'] = time.time()
        
        try:
            while self.running:
                try:
                    data, addr = self.server_socket.recvfrom(4096)
                    if data:
                        self.stats['packets_received'] += 1
                        # Echo the data back
                        self.server_socket.sendto(data, addr)
                        self.stats['packets_sent'] += 1
                        print(f"Echoed {len(data)} bytes to {addr}")
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        print(f"Error in UDP server: {e}")
        except KeyboardInterrupt:
            print("\nShutting down UDP server...")
        finally:
            self.running = False
            self.server_socket.close()
            self._print_stats()
    
    def _run_tcp_server(self):
        """Run TCP echo server"""
        self.running = True
        self.stats['start_time'] = time.time()
        
        try:
            while self.running:
                try:
                    client_socket, addr = self.server_socket.accept()
                    print(f"Client connected from {addr}")
                    
                    # Handle client in a separate thread
                    client_thread = threading.Thread(
                        target=self._handle_tcp_client,
                        args=(client_socket, addr)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        print(f"Error in TCP server: {e}")
        except KeyboardInterrupt:
            print("\nShutting down TCP server...")
        finally:
            self.running = False
            self.server_socket.close()
            self._print_stats()
    
    def _handle_tcp_client(self, client_socket, addr):
        """Handle individual TCP client connection"""
        try:
            while self.running:
                data = client_socket.recv(4096)
                if not data:
                    break
                
                self.stats['packets_received'] += 1
                # Echo the data back
                client_socket.send(data)
                self.stats['packets_sent'] += 1
                print(f"Echoed {len(data)} bytes to {addr}")
                
        except Exception as e:
            print(f"Error handling TCP client {addr}: {e}")
        finally:
            client_socket.close()
            print(f"Client {addr} disconnected")
    
    def stop(self):
        """Stop the server"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
    
    def _print_stats(self):
        """Print server statistics"""
        if self.stats['start_time']:
            duration = time.time() - self.stats['start_time']
            print(f"\nServer Statistics:")
            print(f"  Duration: {duration:.2f} seconds")
            print(f"  Packets received: {self.stats['packets_received']}")
            print(f"  Packets sent: {self.stats['packets_sent']}")
            if duration > 0:
                print(f"  Packets per second: {self.stats['packets_received'] / duration:.2f}")


def signal_handler(signum, frame):
    """Handle Ctrl+C gracefully"""
    print("\nReceived interrupt signal, shutting down...")
    sys.exit(0)


def start_server(host, port, protocol):
    """Start the echo server with given parameters"""
    # Set up signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    
    server = EchoServer(host, port, protocol)
    server.start()

