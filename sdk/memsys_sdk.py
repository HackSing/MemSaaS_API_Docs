# MemSaaS Python SDK
#
# Installation 安装:
#   pip install requests tenacity firebase-admin redis
#
# Usage Example 使用示例:
#   from memsys_sdk import MemSysClient
#   
#   client = MemSysClient(api_key="YOUR_API_KEY")
#   client.warmup_user("user_001", {"nickname": "Alice", "age": 25})
#   client.reset_user("user_001")

import requests
from typing import Dict, Optional, Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


# =============================================================================
# Exceptions 异常类
# =============================================================================

class MemSysError(Exception):
    """Base exception for MemSys SDK errors MemSys SDK 基础异常类"""
    
    def __init__(self, error_code: str, message: str, message_cn: str = "", details: dict = None):
        self.error_code = error_code
        self.message = message
        self.message_cn = message_cn
        self.details = details or {}
        super().__init__(f"[{error_code}] {message}")


class AuthenticationError(MemSysError):
    """Authentication related errors 认证相关错误"""
    pass


class ValidationError(MemSysError):
    """Parameter validation errors 参数验证错误"""
    pass


class UserNotFoundError(MemSysError):
    """User not found error 用户不存在错误"""
    pass


class ConfigurationError(MemSysError):
    """Configuration required error 配置缺失错误"""
    pass


class ServiceError(MemSysError):
    """Service or system errors 服务或系统错误"""
    pass


# =============================================================================
# Main Client 主客户端类
# =============================================================================

class MemSysClient:
    """
    MemSaaS API Client (客户版)
    
    此 SDK 仅包含客户需要的接口：
    - warmup_user: 用户建档
    - reset_user: 用户重置
    - update_config: 更新配置
    
    Args:
        api_key: Your MemSys API Key 您的 MemSys API Key
        base_url: API base URL (optional) API 基础地址（可选）
        timeout: Request timeout in seconds (default: 30) 请求超时时间
    
    Example 示例:
        client = MemSysClient(api_key="ms_xxxxx")
        client.warmup_user("user_001", {"nickname": "Alice"})
    """
    
    DEFAULT_BASE_URL = "https://memsys-api-1076113452918.us-central1.run.app"
    
    def __init__(
        self, 
        api_key: str, 
        base_url: str = None, 
        timeout: int = 30
    ):
        self.api_key = api_key
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({
            "X-API-Key": self.api_key,
            "Content-Type": "application/json"
        })
    
    def _handle_error(self, response: requests.Response) -> None:
        """Handle API error responses 处理 API 错误响应"""
        try:
            error_data = response.json()
        except:
            error_data = {"error_code": "SYS_005", "message": response.text}
        
        error_code = error_data.get("error_code", "UNKNOWN")
        message = error_data.get("message", "Unknown error")
        message_cn = error_data.get("message_cn", "")
        details = error_data.get("details", {})
        
        if error_code.startswith("AUTH_"):
            raise AuthenticationError(error_code, message, message_cn, details)
        elif error_code.startswith("PARAM_"):
            raise ValidationError(error_code, message, message_cn, details)
        elif error_code.startswith("CONFIG_"):
            raise ConfigurationError(error_code, message, message_cn, details)
        elif error_code == "USER_001":
            raise UserNotFoundError(error_code, message, message_cn, details)
        else:
            raise ServiceError(error_code, message, message_cn, details)
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(ServiceError)
    )
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Make API request with retry 带重试的 API 请求"""
        url = f"{self.base_url}{endpoint}"
        response = self._session.request(
            method, url, timeout=self.timeout, **kwargs
        )
        
        if not response.ok:
            self._handle_error(response)
        
        return response.json()
    
    # =========================================================================
    # 客户可用 API Methods
    # =========================================================================
    
    def warmup_user(
        self, 
        user_id: str, 
        initial_biz_data: Dict[str, Any] = None
    ) -> Dict:
        """
        Create a new user profile 创建新用户档案
        
        Args:
            user_id: Unique user identifier 用户唯一标识
            initial_biz_data: Initial business data (optional) 初始业务数据
                支持字段: nickname, gender, age, location, height, weight, 
                         birthday, occupation, language
        
        Returns:
            API response 接口响应
        
        Example 示例:
            client.warmup_user("user_001", {
                "nickname": "Alice",
                "gender": "Female",
                "age": 25,
                "location": "Shanghai"
            })
        """
        payload = {"user_id": user_id}
        if initial_biz_data:
            payload["initial_biz_data"] = initial_biz_data
        
        return self._request("POST", "/api/v1/user/warmup", json=payload)
    
    def reset_user(self, user_id: str) -> Dict:
        """
        Delete all data for a user 删除用户的所有数据
        
        ⚠️ Warning: This action is irreversible!
        ⚠️ 警告：此操作不可逆！
        
        Args:
            user_id: User identifier 用户标识
        
        Returns:
            Deletion status 删除状态
        
        Example 示例:
            client.reset_user("user_001")
        """
        payload = {"user_id": user_id}
        return self._request("POST", "/api/v1/user/reset", json=payload)
    
    def update_config(self, domain_schema: Dict = None) -> Dict:
        """
        Update business configuration 更新业务配置
        
        Args:
            domain_schema: Business data structure 业务数据结构
        
        Returns:
            Update status 更新状态
        
        Example 示例:
            client.update_config(domain_schema={
                "health": {"sleep": {"duration": "string"}}
            })
        """
        payload = {}
        if domain_schema:
            payload["domain_schema"] = domain_schema
        
        return self._request("POST", "/api/v1/system/config", json=payload)
    
    def close(self) -> None:
        """Close the HTTP session 关闭 HTTP 会话"""
        self._session.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# =============================================================================
# Usage Example 使用示例
# =============================================================================

if __name__ == "__main__":
    API_KEY = "YOUR_API_KEY"
    
    with MemSysClient(api_key=API_KEY) as client:
        try:
            # 用户建档
            print("1. Warming up user...")
            result = client.warmup_user("test_user", {
                "nickname": "Test",
                "gender": "Male",
                "age": 30
            })
            print(f"   Result: {result}")
            
        except AuthenticationError as e:
            print(f"Auth Error: {e.error_code} - {e.message}")
        except ConfigurationError as e:
            print(f"Config Error: {e.error_code} - {e.message}")
        except MemSysError as e:
            print(f"API Error: {e.error_code} - {e.message}")
