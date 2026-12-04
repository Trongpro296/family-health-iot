export function createSessionApi(client) {
  return {
    getBootstrap({ signal } = {}) {
      return client.request('/api/bootstrap', { method: 'GET', signal });
    },

    getSession({ signal } = {}) {
      return client.request('/api/session', { method: 'GET', signal });
    },

    login({ login, password }) {
      return client.request('/api/login', {
        method: 'POST',
        body: { login, password },
        csrf: '',
        skipAuthResetOn401: true,
      });
    },

    openDemo() {
      return client.request('/api/demo', {
        method: 'POST',
        body: {},
        csrf: '',
        skipAuthResetOn401: true,
      });
    },

    logout() {
      return client.request('/api/logout', {
        method: 'POST',
        body: {},
        skipAuthResetOn401: true,
      });
    },
  };
}
