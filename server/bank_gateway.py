import socket
from core.ecc_engine import ECCEngine
from cryptography.hazmat.primitives import serialization

# ANSI 颜色定义
CLR_HEADER = "\033[95m"
CLR_BLUE = "\033[94m"
CLR_GREEN = "\033[92m"
CLR_YELLOW = "\033[93m"
CLR_RED = "\033[91m"
CLR_END = "\033[0m"
CLR_BOLD = "\033[1m"

def run_bank_gateway():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('127.0.0.1', 9999))
    server.listen(1)
    print(f"{CLR_HEADER}{CLR_BOLD}=== 跨国银行核心网关 (SWIFT+ 模拟器) ==={CLR_END}")
    print(f"{CLR_BLUE}[系统状态]{CLR_END} 正在监听 9999 端口，等待贸易指令...")

    while True:
        conn, addr = server.accept()
        print(f"\n{CLR_YELLOW}[连接]{CLR_END} 收到来自 {addr} 的入站连接")
        try:
            # 1. 接收出口商公钥
            pub_pem = conn.recv(1024)
            exporter_pub_key = serialization.load_pem_public_key(pub_pem)
            print(f"{CLR_BLUE}[验证]{CLR_END} 已接收出口商公钥 (ECC-SECP256K1)")
            
            # 2. 接收贸易指令内容
            trade_instruction = conn.recv(1024)
            print(f"{CLR_BLUE}[数据]{CLR_END} 指令密文流已到达")
            
            # 3. 接收指令签名
            signature = conn.recv(1024)
            print(f"{CLR_BLUE}[签名]{CLR_END} 收到 ECDSA 数字签名")

            # 4. 验证指令真实性（不可抵赖性）
            print(f"{CLR_YELLOW}[安全验证]{CLR_END} 正在执行密码学一致性检查...")
            if ECCEngine.verify_signature(exporter_pub_key, signature, trade_instruction):
                print(f"{CLR_GREEN}{CLR_BOLD}✅ [验证成功]{CLR_END} 指令完整性校验通过！")
                print(f"{CLR_GREEN}[指令明文]{CLR_END} {trade_instruction.decode()}")
                conn.send(b"SUCCESS: Payment Processed.")
            else:
                print(f"{CLR_RED}{CLR_BOLD}❌ [致命错误]{CLR_END} 签名验证失败！")
                print(f"{CLR_RED}[警告]{CLR_END} 指令在传输过程中可能被篡改，或发起者身份伪造。已触发风险控制拦截。")
                conn.send(b"ERROR: Invalid Digital Signature.")
        except Exception as e:
            print(f"{CLR_RED}[系统故障]{CLR_END} 处理过程中发生异常: {e}")
        finally:
            conn.close()
            print(f"{CLR_YELLOW}[状态]{CLR_END} 连接已关闭，恢复监听。")

if __name__ == "__main__":
    run_bank_gateway()