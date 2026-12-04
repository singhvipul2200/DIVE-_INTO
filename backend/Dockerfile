
# Stage 1: Install production dependencies
FROM node:22-alpine AS deps

WORKDIR /app

COPY package*.json ./

RUN npm ci --omit=dev


# Stage 2: Production runtime
FROM node:22-alpine AS runtime

WORKDIR /app

ENV NODE_ENV=production
ENV PORT=5000

# Copy production dependencies
COPY --from=deps /app/node_modules ./node_modules

# Copy application files
COPY package*.json ./
COPY --chown=node:node src ./src

# Create uploads directory for application uploads
RUN mkdir -p /app/uploads && chown -R node:node /app

# Run as non-root user
USER node

# Backend listens on port 5000
EXPOSE 5000

# Backend health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:'+(process.env.PORT||5000)+'/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"

# Start Express application
CMD ["node", "src/server.js"]
