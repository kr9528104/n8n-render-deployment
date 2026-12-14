FROM docker.n8n.io/n8nio/n8n:latest

# Render provides PORT at runtime (default Render web-service port is 10000).
# n8n must listen on the same port and on all network interfaces.
ENV N8N_LISTEN_ADDRESS=0.0.0.0 \
    N8N_PROTOCOL=https \
    N8N_PROXY_HOPS=1 \
    N8N_DIAGNOSTICS_ENABLED=false

EXPOSE 10000

# Keep PORT configurable by the hosting platform.
CMD ["sh", "-c", "export N8N_PORT=${PORT:-10000}; exec n8n start"]
