# Pinterest Downloader

## Overview

This is a web-based Pinterest media downloader application that allows users to download videos, images, and audio content from Pinterest. The application provides a simple interface where users can paste a Pinterest URL and download the content in various formats and quality levels. Built with Flask as the backend framework and vanilla JavaScript for the frontend, it uses yt-dlp (a youtube-dl fork) as the core download engine to extract and process media from Pinterest URLs.

## Recent Changes (October 2, 2025)

### Mobile-Responsive Navigation
- Added hamburger menu (☰) for mobile devices that appears on screens ≤768px
- Menu toggles navigation links visibility when clicked
- Automatic menu close after link click for better mobile UX
- Smooth animations and transitions for menu interactions

### Enhanced "How It Works" Section
- Added large circular gradient icons for each step (copy, paste, download)
- Numbered badges for visual step indicators
- Detailed explanations for each step
- Better visual hierarchy with improved spacing and typography

### FAQ Section
- Added comprehensive FAQ with 10 common questions
- Expandable/collapsible accordion-style answers
- Animated chevron icons that rotate when expanded
- Smooth transitions for opening/closing answers
- Covers topics: service description, usage, registration, device compatibility, download limits, formats, safety, private content, troubleshooting, and copyright

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Technology Stack**: Vanilla HTML, CSS (with Tailwind CSS), and JavaScript

The frontend is a single-page application (SPA) with server-side rendering for the initial page load. The UI is built with:
- **Tailwind CSS** for responsive styling and modern design
- **Font Awesome** for icons
- **SEO optimization** with meta tags and structured data (JSON-LD schema)

**Design Pattern**: The frontend uses a simple event-driven architecture where user actions trigger API calls to the backend. The interface handles three main workflows:
1. URL input and validation
2. Format selection after video info extraction
3. Download initiation and progress tracking

**Rationale**: This approach was chosen for simplicity and minimal dependencies. No frontend framework (React, Vue, etc.) is needed since the application has straightforward UI requirements. Server-side rendering provides better SEO and faster initial page loads.

### Backend Architecture

**Technology Stack**: Python Flask

The backend follows a simple REST API pattern with the following structure:
- **Route Handlers**: Flask routes handle HTTP requests
- **Service Layer**: `get_video_info()` function encapsulates yt-dlp interaction
- **File Management**: Uses Python's `tempfile` module for temporary storage

**Key Endpoints**:
- `GET /` - Serves the main HTML page
- `POST /api/info` - Extracts video metadata without downloading
- Additional download endpoint (implementation appears incomplete in provided files)

**Architecture Decision**: Stateless request handling with temporary file storage
- **Problem**: Need to process and serve media files without persistent storage overhead
- **Solution**: Generate unique identifiers for each download, store files temporarily, and clean up after serving
- **Pros**: No database required, automatic cleanup, scales horizontally
- **Cons**: Files lost on server restart, not suitable for multi-server deployments without shared storage

**CORS Configuration**: Enabled to allow cross-origin requests, making the API accessible from different domains if needed.

### Media Processing

**Core Technology**: yt-dlp (youtube-dl fork)

The application uses yt-dlp for all media extraction and downloading:
- **Extract video information**: Gets available formats, thumbnails, titles, and metadata
- **Download processing**: Handles format selection and actual file downloads
- **Format filtering**: Deduplicates quality options for user-friendly selection

**Design Decision**: Use yt-dlp instead of direct Pinterest API
- **Rationale**: Pinterest's API has limitations and requires authentication. yt-dlp provides a robust, maintained solution that handles various edge cases and format changes
- **Pros**: Reliable, actively maintained, handles multiple platforms beyond Pinterest
- **Cons**: External dependency that could break if Pinterest changes their structure

### File Storage

**Strategy**: Temporary filesystem storage using Python's `tempfile` module

Files are stored in the system's temporary directory with UUID-based filenames to prevent conflicts. The application generates unique identifiers for each download session.

**Cleanup Strategy**: Relies on operating system temporary directory cleanup policies. For production use, a background job for manual cleanup would be beneficial.

**Alternative Considered**: Direct streaming without file storage
- **Not Chosen Because**: yt-dlp requires writing to disk during processing, and streaming directly would require significant additional complexity

### Error Handling

The application implements basic error handling:
- URL validation on the backend
- Try-catch blocks around yt-dlp operations
- JSON error responses with appropriate HTTP status codes

## External Dependencies

### Third-Party Libraries

1. **yt-dlp** (Python package)
   - Purpose: Media extraction and download engine
   - Usage: Core functionality for interacting with Pinterest and other video platforms
   - Critical dependency for all download operations

2. **Flask** (Python web framework)
   - Purpose: Web server and routing
   - Usage: Handles HTTP requests, serves HTML, and provides REST API endpoints

3. **Flask-CORS** (Python package)
   - Purpose: Cross-Origin Resource Sharing support
   - Usage: Enables API access from different domains

4. **Tailwind CSS** (CDN)
   - Purpose: CSS framework for styling
   - Usage: Responsive design and UI components
   - Delivery: Loaded via CDN (jsdelivr)

5. **Font Awesome** (CDN)
   - Purpose: Icon library
   - Usage: UI icons for buttons and visual elements
   - Delivery: Loaded via CDN

### External Services

**Pinterest**: The application extracts media content from Pinterest URLs. No direct API integration is used; instead, yt-dlp handles the scraping and extraction logic.

### System Dependencies

- **Python 3.x**: Runtime environment
- **Operating System Temp Directory**: Used for temporary file storage

### No Database

This application does not use a database. All operations are stateless, and files are temporarily stored on the filesystem.