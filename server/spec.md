# 서버 상세 스펙

## 하드웨어

### Host Server — Alienware Aurora R12

| 항목 | 사양 | 비고 |
|------|------|------|
| CPU | Intel Core i7-11700KF | 8C/16T, 3.6GHz base |
| GPU | NVIDIA GeForce RTX 3060 | 12GB VRAM, 170W TDP |
| RAM | 32GB DDR4 | |
| Storage | NVMe SSD | |
| Network | Onboard + Intel I350-T2 | PTP 지원 |
| IP | Static IP (LAN) | |
| SSH | Custom port (외부) | DDNS (iptime) |

### 전력 측정 시스템 — RPICT4V3

| 구성품 | 모델 | 역할 |
|-------|------|------|
| HAT Board | RPICT4V3 Master | 전력 측정 메인 보드 |
| CT Sensor | SCT-006 (20A) ×3 | 전류 측정 |
| AC Adapter | AC/AC ×3 | 전압 측정 |
| SBC | Raspberry Pi 4 | 데이터 수집 |

---

## 소프트웨어 스택

| 항목 | 버전 |
|------|------|
| OS | Ubuntu 22.04 LTS Server |
| Hypervisor | KVM/QEMU + libvirt |
| GPU | NVIDIA Driver 570 + CUDA 12.8 |
| LLM | Ollama (nomic-embed-text, llama3.2) |
| 컨테이너 | Docker (예정) |

---

## 초기 설정

```bash
# 필수 패키지
sudo apt update && sudo apt upgrade -y
sudo apt install -y build-essential git python3-pip python3-venv htop tmux vim

# KVM/QEMU
sudo apt install -y qemu-kvm libvirt-daemon-system libvirt-clients bridge-utils virt-manager
sudo usermod -aG libvirt,kvm $USER
sudo systemctl enable --now libvirtd

# NVIDIA
sudo apt install nvidia-driver-570
# CUDA 12.8: https://developer.nvidia.com/cuda-downloads

# Ollama
curl -fsSL https://ollama.com/install.sh | sh
ollama pull nomic-embed-text
ollama pull llama3.2
```

---

## VM 리소스 프로파일

| 프로파일 | vCPU | RAM | 용도 |
|---------|------|-----|------|
| small | 2 | 4GB | 경량 테스트 |
| medium | 4 | 8GB | 기본 실험 |
| large | 6 | 16GB | 고부하 실험 |
| xlarge | 8 | 24GB | 최대 부하 |

```bash
# VM 생성 예시 (medium 프로파일)
virt-install \
    --name vm1 --ram 8192 --vcpus 4 \
    --disk path=/var/lib/libvirt/images/vm1.qcow2,size=50 \
    --os-variant ubuntu22.04 \
    --network bridge=virbr0 \
    --graphics none --console pty,target_type=serial \
    --cdrom ~/iso/ubuntu-22.04-server.iso
```

---

## SSH 설정

```bash
# 외부 접속: 라우터에서 <SSH_PORT> → 22 포트포워딩
ssh -p <SSH_PORT> <USER>@<DDNS_HOST>

# 키 기반 인증 (권장)
ssh-keygen -t ed25519 -C "homeserver"
ssh-copy-id -p <SSH_PORT> <USER>@<DDNS_HOST>
```

---

## RAPL 전력 측정

```bash
# RAPL 접근 권한
echo 'kernel.perf_event_paranoid=0' | sudo tee -a /etc/sysctl.conf
sudo sysctl -p

# 확인
ls /sys/class/powercap/intel-rapl/
cat /sys/class/powercap/intel-rapl/intel-rapl:0/name  # → package-0
```
