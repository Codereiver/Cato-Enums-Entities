# Cato Enums & Entities Explorer

A Python desktop application with Tkinter GUI for exploring enum values and entity lists from the Cato Networks GraphQL API.

> **⚠️ IMPORTANT DISCLAIMER**
> 
> **This is NOT an official Cato Networks release.**

## Overview

This application provides a graphical interface for browsing Cato Networks' GraphQL API schema and exploring entity data. It uses schema introspection to discover available enum types and entities, then displays them in an easy-to-navigate desktop interface.

## Features

- 🔍 **Schema Discovery** - Automatically discovers available enum types using GraphQL introspection
- 📋 **Enum Browser** - Browse all enum types and their values in a dual-pane interface  
- 🗂️ **Entity Explorer** - View entities by type with detailed information in a tree view
- 🔎 **Search Functionality** - Filter entities across all types with global search
- 📊 **Entity Details** - View complete JSON details for any selected entity
- ⚡ **Performance** - Handles pagination automatically for large result sets

## Prerequisites

- **Python 3.x** with tkinter support (usually included)
- **Internet connection** for API access
- **Cato Networks credentials**:
  - Account ID
  - API Key

## Installation

### Basic Installation (Environment Variables Only)
No additional dependencies required - uses Python standard library only:
```bash
git clone <repository-url>
cd Cato-Enums-Entities
```

### Enhanced Installation (with .env file support)
For convenient credential management via .env files:
```bash
git clone <repository-url>
cd Cato-Enums-Entities
pip install -r requirements.txt
```

## Credential Setup

You can provide your Cato Networks credentials in two secure ways:

### Option 1: .env File (Recommended)
1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your credentials:
   ```bash
   CATO_API_KEY=your_actual_api_key_here
   CATO_ACCOUNT_ID=your_actual_account_id_here
   ```

3. Run the application:
   ```bash
   python CatoEE.py
   ```

### Option 2: Environment Variables
```bash
export CATO_API_KEY="your_api_key_here"
export CATO_ACCOUNT_ID="your_account_id_here"
python CatoEE.py
```

## Usage

### Basic Usage
Once credentials are configured (using any method above):
```bash
python CatoEE.py
```

### With Debug Output
```bash
python CatoEE.py -v
```

### With Verbose Debug Output
```bash
python CatoEE.py -V
```

### Command Line Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `-v` | No | Enable verbose logging |
| `-V` | No | Enable very verbose logging (includes API responses) |
| `-b` | No | Show widget borders for UI debugging |

### Examples
```bash
# Using .env file
python CatoEE.py -v

# Using environment variables
export CATO_API_KEY="your-key-here"
export CATO_ACCOUNT_ID="12345"
python CatoEE.py -V
```

## Application Interface

The application window is divided into several sections:

### Left Panel - Enums
- **Enum Types List**: Shows all available enum types from the schema
- **Enum Values List**: Shows values for the selected enum type

### Right Panel - Entities  
- **Entity Types List**: Shows all available entity types
- **Entity Tree**: Displays entities of the selected type with ID, Name, Description, and Helper Fields
- **Search Bar**: Filter entities by any text content
- **Entity Details**: Shows complete JSON for the selected entity

## How It Works

1. **Schema Introspection**: The app first queries the GraphQL schema to discover available enum types
2. **Enum Loading**: All enum types and their values are displayed immediately
3. **Entity Loading**: Entities are loaded on-demand for each entity type
4. **Pagination**: Large result sets are automatically paginated (1000 items per request)
5. **Caching**: All fetched data is cached in memory for fast browsing

## Performance Notes

- The application fetches entities in batches of 1000 to handle large datasets
- All data is cached in memory once loaded
- Search operates on cached data for fast results
- Rate limiting is automatically handled with retry logic

## Troubleshooting

### Common Issues

**"Missing required credentials"**
- Ensure both `CATO_API_KEY` and `CATO_ACCOUNT_ID` are set
- Check that your API key and Account ID are correct
- Verify your `.env` file contains the correct variable names

**Network/SSL Errors**
- The app now properly validates SSL certificates
- Check your internet connection
- Use `-v` or `-V` flags to see detailed error messages

**Rate Limiting**
- The app automatically handles rate limits with 5-second waits
- Enable verbose logging to see rate limit messages

**Slow Loading**
- Large accounts may have thousands of entities
- Loading progress is shown in the console with verbose logging
- Each entity type is loaded separately - you can start browsing enums immediately

### Debug Output

Use the verbose flags to get detailed information:
- `-v`: Shows basic progress and error information
- `-V`: Shows full API requests and responses (very detailed)


## API Information

This application uses the Cato Networks GraphQL API:
- **Endpoint**: `https://api.catonetworks.com/api/v1/graphql2`
- **Authentication**: API key via `x-api-key` header
- **Operations Used**:
  - `IntrospectionQuery`: Discovers schema and enum types
  - `entityLookup`: Fetches entities by type with pagination

## File Structure

```
/
├── CatoEE.py           # Main application
├── .env.example        # Example environment configuration
├── .env                # Your credentials (create from .env.example)
├── requirements.txt    # Optional python-dotenv dependency  
├── CLAUDE.local.md     # Development documentation  
└── README.md           # This file
```

**Note**: Add `.env` to your `.gitignore` to prevent committing credentials!

## License & Disclaimer

This application is provided as a demonstration tool with no official support or warranty. It is not affiliated with or endorsed by Cato Networks. 

- Use at your own risk
- No guarantees of functionality or security
- Not suitable for production environments without additional hardening
- Refer to Cato Networks' terms of service for API usage guidelines

For official Cato Networks products, documentation, and support, visit the official Cato Networks website.
