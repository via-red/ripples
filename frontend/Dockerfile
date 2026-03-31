FROM node:22-alpine AS builder

WORKDIR /app

# Install pnpm globally
RUN npm install -g pnpm@10.6.1

# Copy package files
COPY package*.json pnpm-lock.yaml* ./

# Install dependencies using pnpm
ENV NODE_ENV=production
RUN pnpm install --frozen-lockfile

# Copy application code
COPY . .

# Build the application
RUN pnpm run build

# Production stage
FROM node:22-alpine

WORKDIR /app

# Install serve globally
RUN npm install -g serve

# Copy built application from builder stage
COPY --from=builder /app/build ./build

# Create non-root user
RUN addgroup -g 1001 -S nodejs && \
    adduser -S react -u 1001

# Change ownership to non-root user
RUN chown -R react:nodejs /app
USER react

EXPOSE 3000

CMD ["serve", "-s", "build", "-l", "3000"]