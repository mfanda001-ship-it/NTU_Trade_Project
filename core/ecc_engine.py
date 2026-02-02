import os
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization

class ECCEngine:
    """封装 SECP256K1 曲线（区块链级标准）的运算逻辑"""

    @staticmethod
    def generate_private_key():
        # 生成 SECP256K1 密钥对
        return ec.generate_private_key(ec.SECP256K1())

    @staticmethod
    def save_private_key(private_key, filename, password):
        # 模拟金融级安全存储：使用密码加密私钥并存入 PEM 文件
        encryption_alg = serialization.BestAvailableEncryption(password.encode())
        pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=encryption_alg
        )
        with open(filename, 'wb') as f:
            f.write(pem)

    @staticmethod
    def load_private_key(filename, password):
        # 从本地加载加密的私钥文件
        with open(filename, 'rb') as f:
            pem = f.read()
        return serialization.load_pem_private_key(pem, password=password.encode())

    @staticmethod
    def sign_message(private_key, message: bytes):
        # 执行 ECDSA 签名
        return private_key.sign(message, ec.ECDSA(hashes.SHA256()))

    @staticmethod
    def verify_signature(public_key, signature, message: bytes):
        # 验证数字签名
        try:
            public_key.verify(signature, message, ec.ECDSA(hashes.SHA256()))
            return True
        except Exception:
            return False

    @staticmethod
    def get_public_key_pem(public_key):
        # 导出公钥 PEM 格式，模拟通过网络发送公钥
        return public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )