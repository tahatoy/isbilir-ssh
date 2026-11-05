# Vue arayüzü: derlenir, nginx ile sunulur. Bağlam: repo kökü.
#   docker build -f deploy/web.Dockerfile --build-arg VITE_PUBLIC_URL=https://demo.ornek.com -t isbilir-web .
# API ve Keycloak aynı alan adında (/api, /auth) olduğu için arayüze yalnızca dış adres verilir.
FROM node:24-alpine AS build
ARG VITE_PUBLIC_URL
WORKDIR /web
COPY src/web/package.json src/web/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY src/web/ .
ENV VITE_API_URL=${VITE_PUBLIC_URL} VITE_KEYCLOAK_URL=${VITE_PUBLIC_URL}/auth
RUN npm run build

FROM nginx:1.29-alpine
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /web/dist /usr/share/nginx/html
EXPOSE 80
