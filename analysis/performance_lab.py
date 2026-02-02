import time
from core.ecc_engine import ECCEngine
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes

def run_benchmark():
    print("--- 性能实验室：为何选择 SECP256K1？ ---")
    data = b"High-frequency Trade Command Data"
    
    # 准备环境
    rsa_priv = rsa.generate_private_key(65537, 2048)
    ecc_priv = ECCEngine.generate_private_key()

    # 1. 签名效率测试 (100次)
    start = time.perf_counter()
    for _ in range(100):
        rsa_priv.sign(data, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), 
                      salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())
    rsa_duration = (time.perf_counter() - start) / 100

    start = time.perf_counter()
    for _ in range(100):
        ECCEngine.sign_message(ecc_priv, data)
    ecc_duration = (time.perf_counter() - start) / 100

    print(f"RSA-2048 (传统金融) 平均耗时: {rsa_duration:.6f}s")
    print(f"ECC-256 (本系统) 平均耗时: {ecc_duration:.6f}s")
    
    # 2. 空间效率
    print("\n[空间占用对比]")
    print("RSA-2048 密钥长度: 2048 bits")
    print("ECC-256 密钥长度: 256 bits (更适合物联网及移动端)")
    print("\n结论：ECC 在相同安全强度下，签名速度和空间利用率具备压倒性优势。")

if __name__ == "__main__":
    run_benchmark()