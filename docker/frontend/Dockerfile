# Use a Node.js base image that meets engine requirements
FROM node:20-alpine AS base

# Create the directory structure to maintain proper relative paths
RUN mkdir -p /app/shared /app/frontend

# Set working directory to app root
WORKDIR /app

# Install necessary build tools for alpine
RUN apk add --no-cache libc6-compat python3 make g++

# Copy shared directory for common types (maintaining relative path structure)
COPY shared/. ./shared/

# Copy frontend package files
COPY frontend/package*.json ./frontend/

# Install dependencies (including dev dependencies for build)
RUN cd frontend && npm ci

# Copy frontend source code (excluding node_modules and other unnecessary files via .dockerignore)
COPY frontend/. ./frontend/

# Build the Next.js application
RUN cd frontend && npm run build

# Production stage
FROM node:20-alpine AS production

WORKDIR /app

# Install only production dependencies
RUN apk add --no-cache libc6-compat

# Copy package files
COPY --from=base /app/frontend/package*.json ./
COPY --from=base /app/frontend/package-lock.json ./

# Copy built application
COPY --from=base /app/frontend/.next ./.next
COPY --from=base /app/frontend/next.config.js ./next.config.js
COPY --from=base /app/frontend/tsconfig.json ./tsconfig.json
COPY --from=base /app/frontend/tailwind.config.js ./tailwind.config.js
COPY --from=base /app/frontend/postcss.config.js ./postcss.config.js

# Copy node_modules separately to optimize layer caching
COPY --from=base /app/frontend/node_modules ./node_modules

EXPOSE 3000

# Use npx next start to ensure proper startup
CMD ["sh", "-c", "npx next start"]