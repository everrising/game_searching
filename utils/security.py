"""
安全工具模块
===========

提供API密钥保护、日志脱敏、安全验证等功能。
"""

import re
import os
import logging
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum


class SecurityLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class SecurityCheckResult:
    passed: bool
    level: SecurityLevel
    message: str
    recommendation: str = ""


SENSITIVE_KEY_PATTERNS = [
    r'(?i)(api[_-]?key|apikey)[\s:=]+\s*([a-zA-Z0-9]{8,})',
    r'(?i)(secret[_-]?key|secretkey)[\s:=]+\s*([a-zA-Z0-9]{8,})',
    r'(?i)(password|passwd|pwd)[\s:=]+\s*([^\s]{4,})',
    r'(?i)(token|access[_-]?token)[\s:=]+\s*([a-zA-Z0-9\-._~+/]{16,})',
    r'(?i)(sk-[a-zA-Z0-9]{48,})',
    r'(?i)(ak-[a-zA-Z0-9]{20,})',
    r'(?i)(sk-[a-zA-Z0-9\-_]{32,})',
]

API_KEY_PREFIXES = {
    'openai': ['sk-'],
    'deepseek': ['sk-'],
    'qianwen': ['sk-', 'ak-'],
    'anthropic': ['sk-ant-'],
    'cohere': ['Cohere'],
}


def mask_api_key(key: str, show_prefix: int = 4, show_suffix: int = 4, mask_char: str = '*') -> str:
    if not key or len(key) < (show_prefix + show_suffix + 4):
        return '****'
    
    prefix = key[:show_prefix]
    suffix = key[-show_suffix:]
    mask_length = max(6, len(key) - show_prefix - show_suffix)
    masked = mask_char * mask_length
    
    return f"{prefix}{masked}{suffix}"


def is_likely_api_key(value: str) -> bool:
    if not value or len(value) < 8:
        return False
    
    for pattern in SENSITIVE_KEY_PATTERNS:
        if re.search(pattern, value):
            return True
    
    if len(value) >= 32:
        special_chars = sum(1 for c in value if c in '-_')
        if special_chars >= 2 and value[:3] in ['sk-', 'ak-']:
            return True
    
    return False


def mask_sensitive_data(data: Any) -> Any:
    if isinstance(data, str):
        for pattern in SENSITIVE_KEY_PATTERNS:
            matches = re.finditer(pattern, data)
            result = data
            offset = 0
            for match in list(matches):
                full_match = match.group(0)
                if len(match.groups()) >= 2:
                    key_value = match.group(2)
                    if is_likely_api_key(key_value):
                        masked_key = mask_api_key(key_value)
                        full_masked = full_match.replace(key_value, masked_key)
                        start = match.start() + offset
                        end = match.end() + offset
                        result = result[:start] + full_masked + result[end:]
                        offset += len(full_masked) - len(full_match)
            return result
        
        if is_likely_api_key(data):
            return mask_api_key(data)
        
        return data
    
    elif isinstance(data, dict):
        result = {}
        for key, value in data.items():
            key_lower = key.lower()
            if any(sensitive in key_lower for sensitive in ['api_key', 'apikey', 'secret', 'password', 'token']):
                if isinstance(value, str) and value:
                    result[key] = mask_api_key(value)
                else:
                    result[key] = '****'
            else:
                result[key] = mask_sensitive_data(value)
        return result
    
    elif isinstance(data, list):
        return [mask_sensitive_data(item) for item in data]
    
    elif isinstance(data, tuple):
        return tuple(mask_sensitive_data(item) for item in data)
    
    else:
        return data


class SecurityManager:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._security_level = SecurityLevel.MEDIUM
        self._warnings: List[SecurityCheckResult] = []
        self._hardcoded_keys_found: List[str] = []
        self._initialized = True
        
        self._check_hardcoded_secrets()
    
    def _check_hardcoded_secrets(self):
        pass
    
    def validate_api_key(
        self, 
        key: str, 
        provider: str = "unknown"
    ) -> SecurityCheckResult:
        if not key or not key.strip():
            return SecurityCheckResult(
                passed=False,
                level=SecurityLevel.HIGH,
                message="API密钥为空",
                recommendation="请检查环境变量配置，确保API密钥已正确设置"
            )
        
        key = key.strip()
        
        if len(key) < 16:
            return SecurityCheckResult(
                passed=False,
                level=SecurityLevel.HIGH,
                message=f"API密钥长度异常（{len(key)}字符）",
                recommendation="请确认API密钥是否完整复制"
            )
        
        prefixes = API_KEY_PREFIXES.get(provider.lower(), [])
        if prefixes:
            if not any(key.startswith(p) for p in prefixes):
                return SecurityCheckResult(
                    passed=False,
                    level=SecurityLevel.MEDIUM,
                    message=f"API密钥格式可能不正确（应为{prefixes}开头）",
                    recommendation="请确认您使用的是正确的API密钥格式"
                )
        
        if key.startswith('your-') or key == 'your-api-key-here' or 'example' in key.lower():
            return SecurityCheckResult(
                passed=False,
                level=SecurityLevel.CRITICAL,
                message="检测到示例密钥，请替换为真实密钥",
                recommendation="请从服务商控制台获取真实的API密钥"
            )
        
        return SecurityCheckResult(
            passed=True,
            level=SecurityLevel.LOW,
            message="API密钥格式验证通过"
        )
    
    def check_environment_security(self) -> List[SecurityCheckResult]:
        results: List[SecurityCheckResult] = []
        
        env_keys = [
            'OPENAI_API_KEY',
            'DEEPSEEK_API_KEY',
            'DASHSCOPE_API_KEY',
            'ANTHROPIC_API_KEY',
            'COHERE_API_KEY',
        ]
        
        for key_name in env_keys:
            value = os.environ.get(key_name, '')
            if value:
                validation = self.validate_api_key(value, key_name.split('_')[0].lower())
                if not validation.passed:
                    results.append(validation)
        
        debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
        if debug_mode:
            results.append(SecurityCheckResult(
                passed=False,
                level=SecurityLevel.MEDIUM,
                message="Flask调试模式已开启",
                recommendation="生产环境请禁用调试模式（设置FLASK_DEBUG=false）"
            ))
        
        secret_key = os.environ.get('SECRET_KEY', '')
        if not secret_key or len(secret_key) < 16:
            results.append(SecurityCheckResult(
                passed=False,
                level=SecurityLevel.HIGH,
                message="SECRET_KEY配置不安全",
                recommendation="请设置足够长且随机的SECRET_KEY（至少32字符）"
            ))
        
        return results
    
    def get_security_warnings(self) -> List[SecurityCheckResult]:
        env_warnings = self.check_environment_security()
        return self._warnings + env_warnings
    
    def print_security_report(self):
        warnings = self.get_security_warnings()
        
        if not warnings:
            print("\n[OK] 安全检查通过，未发现安全问题")
            return
        
        print("\n" + "="*60)
        print("              [警告] 安全警告报告")
        print("="*60)
        
        critical = [w for w in warnings if w.level == SecurityLevel.CRITICAL]
        high = [w for w in warnings if w.level == SecurityLevel.HIGH]
        medium = [w for w in warnings if w.level == SecurityLevel.MEDIUM]
        
        for level_name, level_warnings in [("[严重] ", critical), ("[高危] ", high), ("[中等] ", medium)]:
            if level_warnings:
                print(f"\n{level_name}警告 ({len(level_warnings)}项):")
                for i, warning in enumerate(level_warnings, 1):
                    print(f"\n  {i}. {warning.message}")
                    if warning.recommendation:
                        print(f"     [建议] {warning.recommendation}")
        
        print("\n" + "="*60)
        print("提示: 请根据以上建议修复安全问题")
        print("="*60 + "\n")


class MaskedLogFilter(logging.Filter):
    def filter(self, record):
        if hasattr(record, 'msg') and isinstance(record.msg, str):
            record.msg = mask_sensitive_data(record.msg)
        
        if hasattr(record, 'args') and record.args:
            record.args = mask_sensitive_data(record.args)
        
        return True


def setup_secure_logging(logger_name: str = None) -> logging.Logger:
    logger = logging.getLogger(logger_name) if logger_name else logging.getLogger()
    
    for handler in logger.handlers:
        handler.addFilter(MaskedLogFilter())
    
    root_logger = logging.getLogger()
    for handler in root_logger.handlers:
        handler.addFilter(MaskedLogFilter())
    
    return logger


security_manager = SecurityManager()

__all__ = [
    'SecurityManager',
    'SecurityLevel',
    'SecurityCheckResult',
    'mask_api_key',
    'mask_sensitive_data',
    'is_likely_api_key',
    'security_manager',
    'setup_secure_logging',
    'MaskedLogFilter',
]
