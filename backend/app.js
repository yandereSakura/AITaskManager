const express = require('express');
const cors = require('cors');
const path = require('path');

require('dotenv').config();

const adminRouter = require('./routes/admin');
const { ipAllowlist } = require('./middleware/ipAllowlist');
const { rateLimit } = require('./middleware/rateLimit');

const tasksRouter = require('./routes/tasks');
const authRouter = require('./routes/auth');
const { register, httpMetricsMiddleware } = require('./metrics');

const app = express();
app.set('trust proxy', process.env.TRUST_PROXY === 'true' ? 1 : false);
app.use(cors());
app.use(express.json());
app.use(httpMetricsMiddleware);
app.use(express.static(path.join(__dirname, 'public')));


app.get('/metrics', async (req, res) => {
  try {
    res.set('Content-Type', register.contentType);
    res.end(await register.metrics());
  } catch (err) {
    res.status(500).send(err.message);
  }
});

// Ограничение частоты попыток входа
app.use('/auth/login', rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 10
}));

app.use('/tasks', tasksRouter);
app.use('/auth', authRouter);

// Административные маршруты
app.use('/admin', ipAllowlist());
app.use('/admin', adminRouter);

module.exports = app;
