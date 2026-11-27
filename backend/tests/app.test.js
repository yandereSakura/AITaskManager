const request = require('supertest');
const app = require('../app');

describe('Task Manager backend', () => {
  test('GET /admin/users без токена возвращает 401', async () => {
    const response = await request(app).get('/admin/users');

    expect(response.statusCode).toBe(401);
    expect(response.body.error).toBe('Не авторизован');
  });

  test('GET /admin/stats без токена возвращает 401', async () => {
    const response = await request(app).get('/admin/stats');

    expect(response.statusCode).toBe(401);
    expect(response.body.error).toBe('Не авторизован');
  });
});