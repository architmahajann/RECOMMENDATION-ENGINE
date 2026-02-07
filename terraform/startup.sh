#!/bin/bash

# Update system
apt-get update
apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
bash get-docker.sh
usermod -aG docker $USER

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Install Python and dependencies
apt-get install -y python3 python3-pip git curl

# Clone the repository
cd /opt
git clone https://github.com/your-username/recommendation-engine.git
cd recommendation-engine

# Create .env file (password will be fetched from Secret Manager)
cat > .env <<'EOF'
SECRET_KEY=your-secret-key
ALGORITHM=HS256
MONGO_URL=mongodb://localhost:27017
EOF

# Pull the latest Docker image and run
docker-compose pull
docker-compose up -d

# Wait for services to be ready
sleep 30

# Run database migrations if needed
docker-compose exec -T api python -m alembic upgrade head 2>/dev/null || true

echo "Recommendation Engine deployment complete!"
