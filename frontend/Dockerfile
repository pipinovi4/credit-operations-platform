# ---------- BUILD ----------
FROM node:22-alpine AS build

WORKDIR /app

# 1️⃣ Build argument
ARG NEXT_PUBLIC_API_URL
ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}

# 2️⃣ Dependency cache
COPY package*.json ./
RUN npm install

# 3️⃣ Copy public before the build
COPY public ./public

# 4️⃣ Copy the remaining source
COPY . .

ENV NODE_ENV=production

# 🧠 DEBUG: display the value during the build
RUN echo "🌍 Building frontend with NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL"

# 5️⃣ Standalone build
RUN npm run build


# ---------- RUNTIME ----------
FROM node:22-alpine AS runtime

WORKDIR /app

ENV NODE_ENV=production
ENV PORT=3000

# Copy the standalone server (includes node_modules)
COPY --from=build /app/.next/standalone ./

# Copy static files (for loading)
COPY --from=build /app/.next/static ./.next/static

# Copy public
COPY --from=build /app/public ./public

EXPOSE 3000

CMD ["node", "server.js"]
