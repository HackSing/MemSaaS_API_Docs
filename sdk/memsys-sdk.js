/**
 * MemSaaS JavaScript SDK (客户版)
 *
 * Usage Example 使用示例:
 *   import { MemSysClient } from './memsys-sdk.js';
 *   
 *   const client = new MemSysClient('YOUR_API_KEY');
 *   await client.warmupUser('user_001', { nickname: 'Alice', age: 25 });
 */

// =============================================================================
// Exceptions 异常类
// =============================================================================

class MemSysError extends Error {
    constructor(errorCode, message, messageCn = '', details = {}) {
        super(`[${errorCode}] ${message}`);
        this.name = 'MemSysError';
        this.errorCode = errorCode;
        this.messageCn = messageCn;
        this.details = details;
    }
}

class AuthenticationError extends MemSysError {
    constructor(...args) {
        super(...args);
        this.name = 'AuthenticationError';
    }
}

class ValidationError extends MemSysError {
    constructor(...args) {
        super(...args);
        this.name = 'ValidationError';
    }
}

class UserNotFoundError extends MemSysError {
    constructor(...args) {
        super(...args);
        this.name = 'UserNotFoundError';
    }
}

class ConfigurationError extends MemSysError {
    constructor(...args) {
        super(...args);
        this.name = 'ConfigurationError';
    }
}

class ServiceError extends MemSysError {
    constructor(...args) {
        super(...args);
        this.name = 'ServiceError';
    }
}

// =============================================================================
// Main Client 主客户端类
// =============================================================================

/**
 * MemSaaS API Client (客户版)
 * 
 * 此 SDK 仅包含客户需要的接口：
 * - warmupUser: 用户建档
 * - resetUser: 用户重置
 * - updateConfig: 更新配置
 */
class MemSysClient {
    static DEFAULT_BASE_URL = 'https://memsys-api-1076113452918.us-central1.run.app';

    constructor(apiKey, options = {}) {
        this.apiKey = apiKey;
        this.baseUrl = (options.baseUrl || MemSysClient.DEFAULT_BASE_URL).replace(/\/$/, '');
        this.timeout = options.timeout || 30000;
        this.maxRetries = options.maxRetries || 3;
    }

    _handleError(statusCode, errorData) {
        const errorCode = errorData.error_code || 'UNKNOWN';
        const message = errorData.message || 'Unknown error';
        const messageCn = errorData.message_cn || '';
        const details = errorData.details || {};

        if (errorCode.startsWith('AUTH_')) {
            throw new AuthenticationError(errorCode, message, messageCn, details);
        } else if (errorCode.startsWith('PARAM_')) {
            throw new ValidationError(errorCode, message, messageCn, details);
        } else if (errorCode.startsWith('CONFIG_')) {
            throw new ConfigurationError(errorCode, message, messageCn, details);
        } else if (errorCode === 'USER_001') {
            throw new UserNotFoundError(errorCode, message, messageCn, details);
        } else {
            throw new ServiceError(errorCode, message, messageCn, details);
        }
    }

    async _request(method, endpoint, body = null) {
        const url = `${this.baseUrl}${endpoint}`;
        const options = {
            method,
            headers: {
                'X-API-Key': this.apiKey,
                'Content-Type': 'application/json'
            }
        };

        if (body) {
            options.body = JSON.stringify(body);
        }

        let lastError;
        for (let attempt = 1; attempt <= this.maxRetries; attempt++) {
            try {
                const controller = new AbortController();
                const timeoutId = setTimeout(() => controller.abort(), this.timeout);

                const response = await fetch(url, { ...options, signal: controller.signal });
                clearTimeout(timeoutId);

                const data = await response.json().catch(() => ({}));

                if (!response.ok) {
                    this._handleError(response.status, data);
                }

                return data;
            } catch (error) {
                lastError = error;

                if (error instanceof ServiceError && attempt < this.maxRetries) {
                    const delay = Math.min(1000 * Math.pow(2, attempt - 1), 10000);
                    await new Promise(resolve => setTimeout(resolve, delay));
                    continue;
                }

                throw error;
            }
        }

        throw lastError;
    }

    // =========================================================================
    // 客户可用 API Methods
    // =========================================================================

    /**
     * 用户建档
     * @param {string} userId - 用户标识
     * @param {Object} initialBizData - 初始业务数据（可选）
     *   支持字段: nickname, gender, age, location, height, weight, birthday, occupation, language
     */
    async warmupUser(userId, initialBizData = null) {
        const payload = { user_id: userId };
        if (initialBizData) {
            payload.initial_biz_data = initialBizData;
        }
        return this._request('POST', '/api/v1/user/warmup', payload);
    }

    /**
     * 删除用户所有数据
     * ⚠️ 此操作不可逆
     * @param {string} userId - 用户标识
     */
    async resetUser(userId) {
        const payload = { user_id: userId };
        return this._request('POST', '/api/v1/user/reset', payload);
    }

    /**
     * 更新业务配置
     * @param {Object} domainSchema - 业务数据结构
     */
    async updateConfig(domainSchema = null) {
        const payload = {};
        if (domainSchema) {
            payload.domain_schema = domainSchema;
        }
        return this._request('POST', '/api/v1/system/config', payload);
    }
}

// ES Module export
export {
    MemSysClient,
    MemSysError,
    AuthenticationError,
    ValidationError,
    UserNotFoundError,
    ConfigurationError,
    ServiceError
};

// CommonJS export
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        MemSysClient,
        MemSysError,
        AuthenticationError,
        ValidationError,
        UserNotFoundError,
        ConfigurationError,
        ServiceError
    };
}

/*
// 使用示例
import { MemSysClient } from './memsys-sdk.js';

const client = new MemSysClient('YOUR_API_KEY');

// 1. 用户建档
await client.warmupUser('user_001', {
    nickname: 'Alice',
    gender: 'Female',
    age: 25
});

// 2. 删除用户
await client.resetUser('user_001');
*/
