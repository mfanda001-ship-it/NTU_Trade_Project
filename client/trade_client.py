import socket
import os
import json
import time
from core.ecc_engine import ECCEngine

# ANSI 颜色定义
CLR_HEADER = "\033[95m"
CLR_BLUE = "\033[94m"
CLR_GREEN = "\033[92m"
CLR_YELLOW = "\033[93m"
CLR_RED = "\033[91m"
CLR_END = "\033[0m"
CLR_BOLD = "\033[1m"

def send_to_gateway(pub_key, msg_bytes, signature, label="[正常交易]"):
    """执行与网关的通信逻辑"""
    print(f"\n{CLR_BOLD}{CLR_BLUE}=== {label} 开始发起指令 ==={CLR_END}")
    
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.connect(('127.0.0.1', 9999))
        
        # 依次发送公钥、数据、签名
        print(f"{CLR_BLUE}[1/3]{CLR_END} 正在发送出口商身份公钥...")
        client.send(ECCEngine.get_public_key_pem(pub_key))
        time.sleep(0.5) 
        
        print(f"{CLR_BLUE}[2/3]{CLR_END} 正在发送贸易指令数据...")
        client.send(msg_bytes)
        time.sleep(0.5)
        
        print(f"{CLR_BLUE}[3/3]{CLR_END} 正在附加 ECDSA 数字签名...")
        client.send(signature)
        
        print(f"{CLR_YELLOW}[等待]{CLR_END} 银行网关正在处理中...")
        result = client.recv(1024).decode()
        
        if "SUCCESS" in result:
            print(f"{CLR_GREEN}{CLR_BOLD}💰 网关回执: {result}{CLR_END}")
        else:
            print(f"{CLR_RED}{CLR_BOLD}🚫 网关回执: {result}{CLR_END}")
            
        client.close()
    except ConnectionRefusedError:
        print(f"{CLR_RED}[错误]{CLR_END} 无法连接到银行网关，请确保 bank_gateway.py 已启动。")

def run_trade_exporter(tamper=False):
    key_file = "exporter_private_key.pem"
    password = "ntu_crypto_secure"
    
    print(f"{CLR_HEADER}{CLR_BOLD}=== 贸易商终端 (NTU MH6104 Demo) ==={CLR_END}")
    
    # 1. 身份初始化
    if not os.path.exists(key_file):
        print(f"{CLR_YELLOW}[初始化]{CLR_END} 正在生成出口商加密密钥对...")
        priv_key = ECCEngine.generate_private_key()
        ECCEngine.save_private_key(priv_key, key_file, password)
    else:
        print(f"{CLR_BLUE}[加载]{CLR_END} 已加载现有出口商身份 (Private Key Secured)")
        priv_key = ECCEngine.load_private_key(key_file, password)
    
    pub_key = priv_key.public_key()
    
    # 2. 构造跨境支付指令
    instruction = {
        "action": "WIRE_TRANSFER",
        "amount": "500,000 USD",
        "to": "Overseas_Supplier_A",
        "nonce": os.urandom(8).hex()
    }
    msg_bytes = json.dumps(instruction).encode()
    
    # 3. 执行签名 (针对原始数据)
    print(f"{CLR_BLUE}[签名]{CLR_END} 正在使用 SECP256K1 算法对原始指令进行签名...")
    signature = ECCEngine.sign_message(priv_key, msg_bytes)
    
    # 4. 模拟黑客篡改（如果开启）
    if tamper:
        print(f"\n{CLR_RED}{CLR_BOLD}⚠️  [黑客攻击模拟开始]{CLR_END}")
        # 篡改指令中的金额
        instruction["amount"] = "9,999,999 USD"
        print(f"{CLR_RED}[篡改]{CLR_END} 黑客拦截并修改了指令！金额从 500k 变为 {instruction['amount']}")
        # 重新编码，但签名仍是旧的
        msg_bytes = json.dumps(instruction).encode()
        send_to_gateway(pub_key, msg_bytes, signature, label="[被篡改的交易]")
    else:
        send_to_gateway(pub_key, msg_bytes, signature, label="[正常合规交易]")

if __name__ == "__main__":
    import sys
    # 默认运行正常流程，如果带参数 '--tamper' 则模拟篡改
    if len(sys.argv) > 1 and sys.argv[1] == "--tamper":
        run_trade_exporter(tamper=True)
    else:
        # 为了演示，可以先运行一次正常的，再询问或直接演示两种
        run_trade_exporter(tamper=False)
        print("\n" + "="*50)
        print(f"{CLR_BOLD}演示提示：{CLR_END}接下来将模拟黑客篡改场景...")
        time.sleep(2)
        run_trade_exporter(tamper=True)