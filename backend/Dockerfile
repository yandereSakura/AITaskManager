# Этап 1. Сборка React Frontend
FROM node:20-slim AS frontend-build

WORKDIR /frontend

COPY frontend/package*.json ./
RUN npm install

COPY frontend/ ./
RUN npm run build


# Этап 2. Подготовка Backend
FROM node:20-slim

WORKDIR /app

COPY backend/package*.json ./
RUN npm install --omit=dev

COPY backend/ ./

# Перенос собранного React в папку Backend
COPY --from=frontend-build /frontend/build ./public

ENV NODE_ENV=production

EXPOSE 5000

CMD ["node", "index.js"]
