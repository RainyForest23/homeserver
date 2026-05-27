# 🏠 Homeserver

개인 홈서버 구축기 및 설정 문서입니다.

## 서버 스펙

### Alienware Aurora R12

| 항목 | 사양 |
|------|------|
| **CPU** | Intel Core i7-11700KF (8C/16T, 3.6GHz) |
| **GPU** | NVIDIA GeForce RTX 3060 12GB |
| **RAM** | 32GB DDR4 |
| **Storage** | NVMe SSD |
| **OS** | Ubuntu 22.04 LTS |
| **Network** | Static IP (LAN) |
| **SSH** | Custom port · DDNS (iptime) |

### 네트워크 토폴로지

```
Internet
    |
[iptime Router] ─── KT ISP
    |
    ├── [Alienware: <SERVER_IP>]
    │       └── [virbr0: 192.168.122.1]  (KVM 가상화)
    │               ├── VM1: 192.168.122.x
    │               └── VM2: 192.168.122.x
    │
    └── [Raspberry Pi: <PI_IP>]  (전력 측정)
            └── RPICT4V3
```

---

## 프로젝트 목록

| 프로젝트 | 설명 | 상태 |
|---------|------|------|
| [Obsidian Second Brain](./obsidian-second-brain/) | Obsidian + RAG + iCloud 기반 AI 지식 허브 | 구축 중 |
| [Server Setup](./server/) | 서버 초기 설정, KVM, CUDA, 네트워크 | 완료 |

---

## 빠른 접속

```bash
ssh -p <SSH_PORT> <USER>@<DDNS_HOST>
```
