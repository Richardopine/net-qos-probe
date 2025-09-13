#!/usr/bin/env python3
"""
Net-QoS-Probe CLI Entry Point
"""

import argparse
import sys
import os
import yaml
from app.server import start_server
from app.client import start_client


def load_config(config_path):
    """Load configuration from YAML file"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Warning: Config file {config_path} not found, using defaults")
        return {}
    except yaml.YAMLError as e:
        print(f"Error parsing config file {config_path}: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading config file {config_path}: {e}")
        sys.exit(1)


def merge_config_with_args(config, args, command):
    """Merge configuration with command line arguments (CLI args take priority)"""
    merged_args = {}
    
    if command == 'server':
        # Server configuration mapping
        config_server = config.get('server', {})
        merged_args['host'] = getattr(args, 'host', None) or config_server.get('host', '0.0.0.0')
        merged_args['port'] = getattr(args, 'port', None) or config_server.get('port', 8080)
        merged_args['proto'] = getattr(args, 'proto', None) or config_server.get('proto', 'udp')
        
    elif command == 'client':
        # Client configuration mapping
        config_client = config.get('client', {})
        merged_args['server'] = getattr(args, 'server', None) or config_client.get('server', '127.0.0.1')
        merged_args['port'] = getattr(args, 'port', None) or config_client.get('port', 8080)
        merged_args['proto'] = getattr(args, 'proto', None) or config_client.get('proto', 'udp')
        merged_args['duration'] = getattr(args, 'duration', None) or config_client.get('duration', 30)
        merged_args['packet_size'] = getattr(args, 'packet_size', None) or config_client.get('packet-size', 64)
        merged_args['rate_pps'] = getattr(args, 'rate_pps', None) or config_client.get('rate-pps', 100)
    
    return merged_args


def main():
    parser = argparse.ArgumentParser(
        description='Net-QoS-Probe: Network Quality of Service Testing Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Show project information
  python cli.py --about
  
  # Use default config file
  python cli.py --config configs/default.yaml server
  python cli.py --config configs/default.yaml client
  
  # Override config with command line arguments
  python cli.py --config configs/default.yaml server --host 0.0.0.0 --port 8080 --proto udp
  python cli.py --config configs/default.yaml client --server 192.168.1.100 --duration 60
  
  # Use without config file (all defaults)
  python cli.py server --host 0.0.0.0 --port 8080 --proto udp
  python cli.py client --server 192.168.1.100 --port 8080 --proto udp --duration 30 --rate-pps 100
        """
    )
    
    # Global config parameter
    parser.add_argument('--config', default='configs/default.yaml',
                       help='Path to configuration file (default: configs/default.yaml)')
    
    # About parameter
    parser.add_argument('--about', action='store_true',
                       help='Show author information and project description')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Server subcommand
    server_parser = subparsers.add_parser('server', help='Start echo server')
    server_parser.add_argument('--host', 
                              help='Server host address (overrides config)')
    server_parser.add_argument('--port', type=int,
                              help='Server port (overrides config)')
    server_parser.add_argument('--proto', choices=['udp', 'tcp'],
                              help='Protocol type (overrides config)')
    
    # Client subcommand
    client_parser = subparsers.add_parser('client', help='Start client test')
    client_parser.add_argument('--server',
                              help='Server address to connect to (overrides config)')
    client_parser.add_argument('--port', type=int,
                              help='Server port (overrides config)')
    client_parser.add_argument('--proto', choices=['udp', 'tcp'],
                              help='Protocol type (overrides config)')
    client_parser.add_argument('--duration', type=int,
                              help='Test duration in seconds (overrides config)')
    client_parser.add_argument('--packet-size', type=int,
                              help='Packet size in bytes (overrides config)')
    client_parser.add_argument('--rate-pps', type=int,
                              help='Packets per second (overrides config)')
    
    args = parser.parse_args()
    
    # Handle --about parameter
    if args.about:
        print("Net-QoS-Probe")
        print("Made with ☕ and 💻 by 王淞 (Song Wang)")
        print("一个轻量级的网络通信探针工具")
        sys.exit(0)
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Load configuration file
    config = load_config(args.config)
    
    # Merge config with command line arguments
    merged_args = merge_config_with_args(config, args, args.command)
    
    try:
        if args.command == 'server':
            start_server(merged_args['host'], merged_args['port'], merged_args['proto'])
        elif args.command == 'client':
            start_client(merged_args['server'], merged_args['port'], merged_args['proto'], 
                        merged_args['duration'], merged_args['packet_size'], merged_args['rate_pps'])
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

