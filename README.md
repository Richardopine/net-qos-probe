# Net-QoS-Probe

## 项目简介

Net-QoS-Probe 是一个端到端的网络通信探针工具，用于测试时延、丢包、抖动和吞吐量。该工具可以帮助网络管理员和开发者评估网络质量，进行网络性能基准测试。

## 功能特性 (Features)

- **支持 UDP/TCP echo 测试** - 提供灵活的协议选择
- **输出 RTT、丢包率、抖动等指标** - 全面的网络质量评估
- **可配置发送速率与持续时间** - 灵活的测试参数设置
- **后续支持 Docker 部署与 Prometheus 指标导出** - 便于集成到监控系统

## 快速开始 (Quick Start)

### 启动服务器端

```bash
# 使用默认配置文件
python src/cli.py --config configs/default.yaml server

# 使用配置文件并覆盖部分参数
python src/cli.py --config configs/default.yaml server --host 0.0.0.0 --port 8080 --proto udp

# 不使用配置文件（所有参数通过命令行指定）
python src/cli.py server --host 0.0.0.0 --port 8080 --proto udp
```

### 运行客户端测试

```bash
# 使用默认配置文件
python src/cli.py --config configs/default.yaml client

# 使用配置文件并覆盖部分参数
python src/cli.py --config configs/default.yaml client --server 192.168.1.100 --duration 60

# 不使用配置文件（所有参数通过命令行指定）
python src/cli.py client --server 192.168.1.100 --port 8080 --proto udp --duration 30 --rate-pps 100
```

### 参数说明

- `--protocol`: 协议类型 (udp/tcp)
- `--host`: 目标服务器地址
- `--port`: 目标端口
- `--rate`: 发送速率 (包/秒)
- `--duration`: 测试持续时间
- `--packet-size`: 数据包大小 (字节)

## 项目结构 (Project Structure)

```
net-qos-probe/
├── src/                    # 源代码目录
│   ├── client/            # 客户端实现
│   ├── server/            # 服务器端实现
│   ├── common/            # 公共模块
│   └── utils/             # 工具函数
├── tests/                 # 测试文件
│   ├── unit/              # 单元测试
│   └── integration/       # 集成测试
├── configs/               # 配置文件
│   ├── server.yaml        # 服务器配置
│   └── client.yaml        # 客户端配置
├── docs/                  # 文档
├── scripts/               # 构建和部署脚本
├── docker/                # Docker 相关文件
├── Cargo.toml             # Rust 项目配置
└── README.md              # 项目说明文档
```

## 输出指标

- **RTT (Round Trip Time)**: 往返时延
- **Packet Loss Rate**: 丢包率
- **Jitter**: 抖动 (RTT 的标准差)
- **Throughput**: 吞吐量
- **Min/Max/Avg RTT**: 最小/最大/平均 RTT

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置文件

项目支持 YAML 配置文件，默认配置文件为 `configs/default.yaml`：

```yaml
# Server configuration
server:
  host: "0.0.0.0"
  port: 8080
  proto: "udp"  # udp or tcp

# Client configuration  
client:
  server: "127.0.0.1"
  port: 8080
  proto: "udp"
  duration: 30
  packet-size: 64
  rate-pps: 100
```

命令行参数优先级高于配置文件设置。

### 输出示例

测试结果将以彩色表格形式显示，包含以下指标：

- **Sent**: 发送包数 (绿色)
- **Received**: 接收包数 (绿色)
- **Loss%**: 丢包率 (绿色<1%, 黄色1-5%, 红色>5%)
- **Avg RTT**: 平均往返时延 (绿色<50ms, 黄色50-100ms, 红色>100ms)
- **Jitter**: 抖动 (绿色<10ms, 黄色10-25ms, 红色>25ms)
- **Throughput**: 吞吐量 (绿色>1000kbps, 黄色100-1000kbps, 红色<100kbps)

### 图表输出

测试完成后会自动生成 RTT 折线图并保存到 `results/latency.png`，包含：
- RTT 随时间变化曲线
- 平均 RTT 参考线
- 详细统计信息文本框
- 高分辨率 PNG 格式 (300 DPI)

## 开发计划

- [ ] 基础 UDP/TCP echo 实现
- [ ] 命令行参数解析
- [ ] 统计指标计算
- [ ] 配置文件支持
- [ ] Docker 容器化
- [ ] Prometheus 指标导出
- [ ] Web 界面
- [ ] 多线程并发测试

## 贡献指南

欢迎提交 Issue 和 Pull Request 来改进这个项目。

## License

MIT License

Copyright (c) 2024 Net-QoS-Probe Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
