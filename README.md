# Social Hook

Multi-platform social media scraper with support for GitHub, Instagram, and Twitter/X.

## Services

- **GitHub Scraper** - Port 5000
- **Instagram Scraper** - Port 5001  
- **Twitter Scraper** - Port 5003
- **Handler** - Port 8000 (Unified API)

## Quick Start

### Option 1: Local Development (PowerShell)

```powershell
# Setup
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirement.txt

# Run all services (not using docker)
.\start-services.ps1

# Health check
curl http://localhost:8000/sanity
```

### Option 2: Docker

```bash
# Build and run
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Setup Credentials

Call `/login` endpoint on each service to save cookies:

```bash
POST http://localhost:5001/login  # Instagram
POST http://localhost:5003/login  # Twitter
```

GitHub requires token in `credentials/github.env`:
```
GITHUB_TOKEN=your_token_here
```

## API Usage

### Scrape All Platforms
```bash
POST http://localhost:8000/scrape_all
Content-Type: application/json

{
  "github_usernames": ["username1"],
  "instagram_urls": ["https://instagram.com/username2"],
  "xtwitter_urls": ["https://x.com/username3"],
  "total_posts": 5,
  "trainee_id": "optional_id"
}
```

### Individual Scrapers
```bash
POST http://localhost:5000/scrape  # GitHub
POST http://localhost:5001/scrape  # Instagram
POST http://localhost:5003/scrape  # Twitter
```
