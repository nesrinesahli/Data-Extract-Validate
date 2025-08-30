# Data-Extract-Validate

## Overview
The **InfoParser** class provides a set of utilities to validate and extract information from various types of data, such as dates, emails, phone numbers, IP addresses, gender, and passwords. This project depends on external files and libraries, including:

- `free.txt`: A file containing a list of free domains.
- `GeoLite2-City.mmdb`: A GeoIP database for location information.

## Features
- **Date Transformation**: Convert a wide variety of date formats to a standardized format.
- **Email and Domain Extraction**: Extract and validate emails and domains.
- **Phone Number Extraction**: Validate and clean phone numbers.
- **Password Hash Type Identification**: Identify common password hash types.
- **Geolocation Lookup**: Get country and address details from an IP address using the GeoLite2 database.

## Dependencies
1. `geoip2`: To interact with the GeoIP database.
2. `password_strength`: To analyze password complexity and strength.
3. `tldextract`: To extract domain names from URLs.
4. A **GeoLite2-City.mmdb** database file (not included due to licensing restrictions).
5. A **free.txt** file containing free domain names (not included).

## How to Use
1. Install dependencies:
   ```bash
   pip install geoip2 password-strength tldextract
