#!/usr/bin/env python3
"""
VPN 連線狀態檢查工具
支援 macOS 系統的 VPN 檢查
"""

import subprocess
import sys
import re

def check_vpn_by_interface():
    """透過檢查網路介面判斷 VPN 是否連線"""
    try:
        # 執行 ifconfig 檢查 VPN 相關介面
        result = subprocess.run(
            ['ifconfig'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return False, "無法執行 ifconfig"
        
        output = result.stdout
        
        # 常見的 VPN 介面名稱
        vpn_interfaces = [
            'utun',      # macOS VPN 常見介面
            'ppp',       # Point-to-Point Protocol
            'ipsec',     # IPSec VPN
            'tun',       # TUN 介面
            'tap',       # TAP 介面
        ]
        
        found_interfaces = []
        for line in output.split('\n'):
            for vpn_if in vpn_interfaces:
                if line.startswith(vpn_if) and 'inet' in output:
                    # 檢查是否有 IP 位址
                    interface_name = line.split(':')[0]
                    if interface_name not in found_interfaces:
                        found_interfaces.append(interface_name)
        
        if found_interfaces:
            return True, f"VPN 已連線（介面: {', '.join(found_interfaces)}）"
        else:
            return False, "未偵測到 VPN 介面"
            
    except subprocess.TimeoutExpired:
        return False, "檢查 VPN 時逾時"
    except Exception as e:
        return False, f"檢查 VPN 時發生錯誤: {str(e)}"


def check_vpn_by_route():
    """透過檢查路由表判斷 VPN 是否連線"""
    try:
        # 執行 netstat 檢查路由
        result = subprocess.run(
            ['netstat', '-rn'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return False, "無法執行 netstat"
        
        output = result.stdout
        
        # 檢查是否有 VPN 相關路由
        # VPN 通常會有非本地網段的路由
        lines = output.split('\n')
        vpn_routes = []
        
        for line in lines:
            # 檢查是否有非標準路由（可能是 VPN）
            if re.search(r'\d+\.\d+\.\d+\.\d+', line):
                parts = line.split()
                if len(parts) >= 4:
                    destination = parts[0]
                    gateway = parts[1]
                    # 如果 gateway 不是本地或標準網關，可能是 VPN
                    if gateway not in ['127.0.0.1', 'localhost', '*'] and '.' in gateway:
                        if destination not in ['default', '127.0.0.1', 'localhost']:
                            vpn_routes.append(f"{destination} -> {gateway}")
        
        if vpn_routes:
            return True, f"VPN 路由存在: {vpn_routes[0]}"
        else:
            return False, "未偵測到 VPN 路由"
            
    except subprocess.TimeoutExpired:
        return False, "檢查路由時逾時"
    except Exception as e:
        return False, f"檢查路由時發生錯誤: {str(e)}"


def check_vpn_by_process():
    """透過檢查 VPN 相關進程判斷"""
    try:
        # 常見的 VPN 進程名稱
        vpn_processes = [
            'openvpn',
            'vpn',
            'cisco',
            'forticlient',
            'nordvpn',
            'expressvpn',
            'surfshark',
            'wireguard',
        ]
        
        result = subprocess.run(
            ['ps', 'aux'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return False, "無法檢查進程"
        
        output = result.stdout.lower()
        found_processes = []
        
        for vpn_proc in vpn_processes:
            if vpn_proc in output:
                found_processes.append(vpn_proc)
        
        if found_processes:
            return True, f"偵測到 VPN 進程: {', '.join(found_processes)}"
        else:
            return False, "未偵測到 VPN 進程"
            
    except subprocess.TimeoutExpired:
        return False, "檢查進程時逾時"
    except Exception as e:
        return False, f"檢查進程時發生錯誤: {str(e)}"


def check_vpn_by_custom_host(host):
    """透過嘗試連線特定主機判斷 VPN 是否可用"""
    try:
        import socket
        
        # 嘗試解析主機名稱
        try:
            ip = socket.gethostbyname(host)
            return True, f"可以解析主機 {host} -> {ip}"
        except socket.gaierror:
            return False, f"無法解析主機 {host}，可能 VPN 未連線"
            
    except Exception as e:
        return False, f"檢查主機時發生錯誤: {str(e)}"


def check_vpn(methods=['interface', 'route'], custom_host=None):
    """
    檢查 VPN 連線狀態
    
    Args:
        methods: 檢查方法列表，可選 'interface', 'route', 'process', 'host'
        custom_host: 自訂主機名稱（用於 host 方法）
    
    Returns:
        (is_connected, message): (是否連線, 訊息)
    """
    results = []
    
    # 依序嘗試各種檢查方法
    if 'interface' in methods:
        connected, msg = check_vpn_by_interface()
        results.append(('介面檢查', connected, msg))
        if connected:
            return True, msg
    
    if 'route' in methods:
        connected, msg = check_vpn_by_route()
        results.append(('路由檢查', connected, msg))
        if connected:
            return True, msg
    
    if 'process' in methods:
        connected, msg = check_vpn_by_process()
        results.append(('進程檢查', connected, msg))
        if connected:
            return True, msg
    
    if 'host' in methods and custom_host:
        connected, msg = check_vpn_by_custom_host(custom_host)
        results.append(('主機檢查', connected, msg))
        if connected:
            return True, msg
    
    # 如果所有方法都失敗，返回詳細資訊
    details = '; '.join([f"{name}: {msg}" for name, connected, msg in results])
    return False, f"VPN 未連線。檢查結果: {details}"


def main():
    """主程式（用於測試）"""
    print("=" * 50)
    print("VPN 連線狀態檢查")
    print("=" * 50)
    
    # 檢查 VPN（使用多種方法）
    is_connected, message = check_vpn(
        methods=['interface', 'route', 'process']
    )
    
    if is_connected:
        print(f"✅ {message}")
        return 0
    else:
        print(f"❌ {message}")
        print("\n建議：")
        print("1. 確認 VPN 應用程式已啟動")
        print("2. 確認 VPN 已成功連線")
        print("3. 檢查網路設定")
        return 1


if __name__ == '__main__':
    sys.exit(main())
