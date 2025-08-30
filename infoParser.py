import re
from datetime import datetime
import tldextract
import geoip2.database
from password_strength import PasswordStats

geoip_db_path = "Path/to/GeoLite2-City.mmdb_file"
reader = geoip2.database.Reader(geoip_db_path)
free_domains_file = "Path/to/free.txt_file"

# Read Free Domains
def read_free_domains(file_path):
    with open(file_path, 'r') as f:
        return [line.strip().lower() for line in f.readlines()]

class InfoParser:

    def __init__(self):
        pass



    # Extract date and convert it to needed format if info representing date is valid
    @staticmethod
    def transform_date(date_str):

        iso_regex = r'(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2}\.\d+)?'
        iso_match = re.match(iso_regex, date_str)
        date_formats = [
            '%Y-%m-%d',                # 2015-06-19
            '%d/%m/%Y',                # 19/06/2015
            '%m/%d/%Y',                # 06/19/2015
            '%d-%m-%Y',                # 19-06-2015
            '%m-%d-%Y',                # 06-19-2015
            '%d.%m.%Y',                # 19.06.2015

            '%b %d, %Y',               # Jun 19, 2015
            '%d %b %Y',                # 19 Jun 2015
            '%d-%b-%Y',                # 25-Apr-2016
            '%b-%d-%Y',                # Apr-25-2016

            '%B %d, %Y',               # June 19, 2015
            '%d %B %Y',                # 19 June 2015
            '%d-%B-%Y',                # 19-June-2015
            '%B-%d-%Y',                # June-19-2015

            '%Y/%m/%d',                # 2015/06/19
            '%Y.%m.%d',                # 2015.06.19

            # With time
            '%Y-%m-%d %H:%M:%S',       # 2022-08-01 12:41:24
            '%d.%m.%Y %H:%M',          # 14.08.2021 13:18
            '%b %d, %Y %I:%M:%S %p',   # Jun 19, 2015 12:07:16 PM
            '%d/%m/%Y %H:%M:%S',       # 19/06/2015 23:15:59
            '%m/%d/%Y %I:%M:%S %p',    # 06/19/2015 12:07:16 PM
            '%Y/%m/%d %H:%M:%S',       # 2015/06/19 12:07:16
            '%Y.%m.%d %H:%M:%S',       # 2015.06.19 12:07:16
            '%d-%b-%Y %H:%M:%S',       # 25-Apr-2016 14:35:00

            # ISO 8601
            '%Y-%m-%dT%H:%M:%S',       # 2015-06-19T12:07:16
            '%Y-%m-%dT%H:%M:%S.%fZ',   # 2015-06-19T12:07:16.123Z
            '%Y-%m-%dT%H:%M:%SZ',      # 2015-06-19T12:07:16Z

            # With timezone info (if parsing libraries support it)
            '%Y-%m-%d %H:%M:%S%z',     # 2015-06-19 12:07:16+0000
            '%Y-%m-%dT%H:%M:%S%z',     # 2015-06-19T12:07:16+0000

            # Compact formats (e.g., used in filenames or logs)
            '%Y%m%d',                  # 20150619
            '%d%m%Y',                  # 19062015
            '%Y%m%d%H%M%S',            # 20150619120716
            '%Y-%m-%d %H:%M:%S.%f',   # 2015-10-31 15:37:06.0

            # Weekday-included formats (less common)
            '%A, %d %B %Y',            # Friday, 19 June 2015
            '%a, %d %b %Y',            # Fri, 19 Jun 2015
        ]

        
        if date_str in ['0000-00-00', '00-00-0000', '0/0/0', '0-0-0', '00/00/0000', '0000-00-00 00:00:00', '1', '0', 'nan', 'null']:
            return None
        
        # Check if the input is a timestamp (in milliseconds or seconds)
        elif date_str.isdigit():
            timestamp = int(date_str)
            # Determine if the timestamp is in milliseconds (13 digits) or seconds (10 digits)
            if len(date_str) == 13:  # milliseconds
                date_obj = datetime.fromtimestamp(timestamp / 1000)
            elif len(date_str) == 10 or len(date_str) == 9:  # seconds
                date_obj = datetime.fromtimestamp(timestamp)

            else:
                raise ValueError(f"Timestamp {date_str} length is not supported")
            return date_obj.strftime('%Y-%m-%d')
        
        # Check for ISO 8601 format with regex
        elif iso_match:
            year, month, day = iso_match.group(1), iso_match.group(2), iso_match.group(3)
            # Extra validation: year must be 4 digits and a valid year
            if len(year) != 4:
                return None
            try:
                date_obj = datetime.strptime(f"{year}-{month}-{day}", '%Y-%m-%d')
                return date_obj.strftime('%Y-%m-%d')
            except ValueError:
                return None
            
        # Try parsing the date in known formats
        else:
            for date_format in date_formats:
                try:
                    date_obj = datetime.strptime(date_str, date_format)
                    # Double-check year length
                    if date_obj.year < 1000:
                        return None
                    return date_obj.strftime('%Y-%m-%d')
                except ValueError:
                    continue
        # print(f"Date format for {date_str} is not supported")
        return None
    


    # Extract email and domain name if info representing email is valid
    @staticmethod
    def get_email(email):
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        if re.match(email_pattern, email):
            return email.lower().strip(), email.split('@')[1].lower().strip()
        
        # print(f"Email {email} doesn't match a valid format")
        return '', ''
    

    
    # Verify whether email is valid (returns True)
    @staticmethod
    def valid_email(email):
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        return bool(re.fullmatch(email_pattern, email))
    

    # Extract phone number if info representing it is valid
    @staticmethod
    def extract_phone(phone):
        phone_pattern = r'^\(?\+?\d{1,4}\)?[\s.-]?\(?\d{1,4}\)?([\s.-]?\d{1,4}){1,4}$'
        if re.match(phone_pattern, phone):
            return re.sub(r'\D', '', phone)
        
        #print(f"Phone number {phone} doesn't match a valid format")
        return ''
    
    @staticmethod
    def parse_gender(gender):
        g = str(gender).lower()
        if g in ['f', 'female', '0', 'femme', 'woman']:
            return 'female'
        elif g in ['m', 'male', '1', 'homme', 'man']:
            return 'male'
        else:
            return ''

    # Extract hash type from a hashed password if detected
    @staticmethod
    def extract_hashtype(hash_value):
        
        # regex pattern for [SHA-512, SHA-256, SHA-1, MD5, bcrypt, phpass]
        # regex pattern for [SHA-512, SHA-256, SHA-1, MD5, bcrypt, phpass]
        hashtypes = {
            "SHA-512": r"[a-fA-F0-9]{128}",
            "SHA-256": r"[a-fA-F0-9]{64}",
            "SHA-1": r"[a-fA-F0-9]{40}",
            "MD5": r"\b[a-fA-F0-9]{16,32}\b",
            "bcrypt": r"\$2[ayb]\$\d{2}\$[./A-Za-z0-9]{22,}",
            "phpass": r"\$[PH]\$[a-zA-Z0-9./]{31}",
            "Argon2": r"^\$argon2id\$v=19\$m=\d+,t=\d+,p=\d+\$[A-Za-z0-9+/=]+\$[A-Za-z0-9+/=]+$",
            "pbkdf2_sha256": r"^pbkdf2_sha256\$\d+\$[A-Za-z0-9+/=]+\$[A-Za-z0-9+/=]+$",
            "sha512_crypt": r"^\$6\$[A-Za-z0-9./]+\$[A-Za-z0-9./]{86}$",
            "drupal": r"\$S\$[a-zA-Z0-9./]{52,60}",
            "drupal_phpass": r"\$S\$[a-zA-Z0-9./]{52}",
            "base64": r"(?:[A-Za-z0-9+/]{16,}={1,2})",
            "md5crypt": r"\$1\$[a-zA-Z0-9./]{1,16}\$[a-zA-Z0-9./]{22}"
        }
    
        for hashtype, pattern in hashtypes.items():
            if re.match(pattern, hash_value):
                return hashtype

        #print(f"Could not identify hashed password {hash_value}")
        return ''
    

    # Extract ip address if it matches a valid format
    @staticmethod
    def extract_ipaddress(ip):
        #regex patterns for ipv4 and ipv6
        ipv4_pattern = r'\b((25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])\.){3}(25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9]?[0-9])\b'
        ipv6_pattern = r'\b((?:[A-Fa-f0-9]{1,4}:){7}[A-Fa-f0-9]{1,4}|(?:[A-Fa-f0-9]{1,4}:){1,7}:|:(?::[A-Fa-f0-9]{1,4}){1,7}|::|[A-Fa-f0-9]{1,4}::[A-Fa-f0-9]{1,4}(:[A-Fa-f0-9]{1,4}){0,5})\b'

        if re.match(ipv4_pattern, ip) or re.match(ipv6_pattern, ip):
            return ip
        # if ip != '':
        #     print(f"IP {ip} doesn't match a valid format")
        return ''
    

    # Extract host domain from a host/ url
    @staticmethod
    def extract_hostdomain(url):
        extracted = tldextract.extract(url)
        hostdomain = f"{extracted.domain}.{extracted.suffix}"
        return hostdomain

    @staticmethod
    def extract_country_from_domain(domain):
        country_domains = {".ac", ".ad", ".ae", ".af", ".ag", ".ai", ".al", ".am", ".ao", ".aq", ".ar", ".as", ".at", ".au",
                        ".aw", ".ax",
                        ".az", ".ba", ".bb", ".bd", ".be", ".bf", ".bg", ".bh", ".bi", ".bj", ".bm", ".bn", ".bo", ".br",
                        ".bs", ".bt", ".bv", ".bw", ".by", ".bz",
                        ".ca", ".cc", ".cd", ".cf", ".cg", ".ch", ".ci", ".ck", ".cl", ".cm", ".cn", ".co", ".cr", ".cu",
                        ".cv", ".cw", ".cx", ".cy", ".cz", ".de",
                        ".dj", ".dk", ".dm", ".do", ".dz", ".ec", ".ee", ".eg", ".er", ".es", ".et", ".eu", ".fi", ".fj",
                        ".fk", ".fm", ".fo", ".fr", ".ga", ".gb",
                        ".gd", ".ge", ".gf", ".gg", ".gh", ".gi", ".gl", ".gm", ".gn", ".gp", ".gq", ".gr", ".gs", ".gt",
                        ".gu", ".gw", ".gy", ".hk", ".hm", ".hn",
                        ".hr", ".ht", ".hu", ".id", ".ie", ".il", ".im", ".in", ".io", ".iq", ".ir", ".is", ".it", ".je",
                        ".jm", ".jo", ".jp", ".ke", ".kg", ".kh",
                        ".ki", ".km", ".kn", ".kp", ".kr", ".kw", ".ky", ".kz", ".la", ".lb", ".lc", ".li", ".lk", ".lr",
                        ".ls", ".lt", ".lu", ".lv", ".ly", ".ma",
                        ".mc", ".md", ".me", ".mg", ".mh", ".mk", ".ml", ".mm", ".mn", ".mo", ".mp", ".mq", ".mr", ".ms",
                        ".mt", ".mu", ".mv", ".mw", ".mx", ".my",
                        ".mz", ".na", ".nc", ".ne", ".nf", ".ng", ".ni", ".nl", ".no", ".np", ".nr", ".nu", ".nz", ".om",
                        ".pa", ".pe", ".pf", ".pg", ".ph", ".pk",
                        ".pl", ".pm", ".pn", ".pr", ".ps", ".pt", ".pw", ".py", ".qa", ".re", ".ro", ".rs", ".ru", ".rw",
                        ".sa", ".sb", ".sc", ".sd", ".se", ".sg",
                        ".sh", ".si", ".sj", ".sk", ".sl", ".sm", ".sn", ".so", ".sr", ".ss", ".st", ".sv", ".sx", ".sy",
                        ".sz", ".tc", ".td", ".tf", ".tg", ".th",
                        ".tj", ".tk", ".tl", ".tm", ".tn", ".to", ".tr", ".tt", ".tv", ".tw", ".tz", ".ua", ".ug", ".uk",
                        ".us", ".uy", ".uz", ".va", ".vc", ".ve",
                        ".vg", ".vi", ".vn", ".vu", ".wf", ".ws", ".ye", ".yt", ".za", ".zm", ".zw"}

        for country_code in country_domains:
            if domain.endswith(country_code):
                return country_code.upper()[1:]  # Remove the leading dot and convert to uppercase
        return ''


    @staticmethod
    def get_geoip(ip):
        try:
            response = reader.city(ip)
            country = response.country.iso_code,
            address = ', '.join([response.city.name, response.subdivisions.most_specific.name])
            return country[0], address
        except:
            return '', ''
    
    @staticmethod
    def format_country(country_name):
        country_dict = {
            "Ascension Island": "ac", "Andorra": "ad", "United Arab Emirates": "ae", "Afghanistan": "af", 
            "Antigua and Barbuda": "ag", "Anguilla": "ai", "Albania": "al", "Armenia": "am", "Angola": "ao", 
            "Antarctica": "aq", "Argentina": "ar", "American Samoa": "as", "Austria": "at", "Australia": "au", 
            "Aruba": "aw", "Aland Islands": "ax", "Azerbaijan": "az", "Bosnia and Herzegovina": "ba", "Barbados": "bb", 
            "Bangladesh": "bd", "Belgium": "be", "Burkina Faso": "bf", "Bulgaria": "bg", "Bahrain": "bh", 
            "Burundi": "bi", "Benin": "bj", "Bermuda": "bm", "Brunei": "bn", "Bolivia": "bo", "Brazil": "br", 
            "Bahamas": "bs", "Bhutan": "bt", "Bouvet Island": "bv", "Botswana": "bw", "Belarus": "by", "Belize": "bz", 
            "Canada": "ca", "Cocos Islands": "cc", "Democratic Republic of the Congo": "cd", "Central African Republic": "cf", 
            "Republic of the Congo": "cg", "Switzerland": "ch", "Ivory Coast": "ci", "Cook Islands": "ck", "Chile": "cl", 
            "Cameroon": "cm", "China": "cn", "Colombia": "co", "Costa Rica": "cr", "Cuba": "cu", "Cape Verde": "cv", 
            "Curacao": "cw", "Christmas Island": "cx", "Cyprus": "cy", "Czech Republic": "cz", "Germany": "de", 
            "Djibouti": "dj", "Denmark": "dk", "Dominica": "dm", "Dominican Republic": "do", "Algeria": "dz", 
            "Ecuador": "ec", "Estonia": "ee", "Egypt": "eg", "Eritrea": "er", "Spain": "es", "Ethiopia": "et", 
            "European Union": "eu", "Finland": "fi", "Fiji": "fj", "Falkland Islands": "fk", "Micronesia": "fm", 
            "Faroe Islands": "fo", "France": "fr", "Gabon": "ga", "United Kingdom": "gb", "Grenada": "gd", 
            "Georgia": "ge", "French Guiana": "gf", "Guernsey": "gg", "Ghana": "gh", "Gibraltar": "gi", "Greenland": "gl", 
            "Gambia": "gm", "Guinea": "gn", "Guadeloupe": "gp", "Equatorial Guinea": "gq", "Greece": "gr", "South Georgia": "gs", 
            "Guatemala": "gt", "Guam": "gu", "Guinea-Bissau": "gw", "Guyana": "gy", "Hong Kong": "hk", "Heard Island": "hm", 
            "Honduras": "hn", "Croatia": "hr", "Haiti": "ht", "Hungary": "hu", "Indonesia": "id", "Ireland": "ie", 
            "Israel": "il", "Isle of Man": "im", "India": "in", "British Indian Ocean Territory": "io", "Iraq": "iq", 
            "Iran": "ir", "Iceland": "is", "Italy": "it", "Jersey": "je", "Jamaica": "jm", "Jordan": "jo", "Japan": "jp", 
            "Kenya": "ke", "Kyrgyzstan": "kg", "Cambodia": "kh", "Kiribati": "ki", "Comoros": "km", "Saint Kitts and Nevis": "kn", 
            "North Korea": "kp", "South Korea": "kr", "Kuwait": "kw", "Cayman Islands": "ky", "Kazakhstan": "kz", "Laos": "la", 
            "Lebanon": "lb", "Saint Lucia": "lc", "Liechtenstein": "li", "Sri Lanka": "lk", "Liberia": "lr", "Lesotho": "ls", 
            "Lithuania": "lt", "Luxembourg": "lu", "Latvia": "lv", "Libya": "ly", "Morocco": "ma", "Monaco": "mc", 
            "Moldova": "md", "Montenegro": "me", "Madagascar": "mg", "Marshall Islands": "mh", "North Macedonia": "mk", 
            "Mali": "ml", "Myanmar": "mm", "Mongolia": "mn", "Macau": "mo", "Northern Mariana Islands": "mp", "Martinique": "mq", 
            "Mauritania": "mr", "Montserrat": "ms", "Malta": "mt", "Mauritius": "mu", "Maldives": "mv", "Malawi": "mw", 
            "Mexico": "mx", "Malaysia": "my", "Mozambique": "mz", "Namibia": "na", "New Caledonia": "nc", "Niger": "ne", 
            "Norfolk Island": "nf", "Nigeria": "ng", "Nicaragua": "ni", "Netherlands": "nl", "Norway": "no", "Nepal": "np", 
            "Nauru": "nr", "Niue": "nu", "New Zealand": "nz", "Oman": "om", "Panama": "pa", "Peru": "pe", 
            "French Polynesia": "pf", "Papua New Guinea": "pg", "Philippines": "ph", "Pakistan": "pk", "Poland": "pl", 
            "Saint Pierre and Miquelon": "pm", "Pitcairn Islands": "pn", "Puerto Rico": "pr", "Palestine": "ps", 
            "Portugal": "pt", "Palau": "pw", "Paraguay": "py", "Qatar": "qa", "Reunion": "re", "Romania": "ro", 
            "Serbia": "rs", "Russia": "ru", "Rwanda": "rw", "Saudi Arabia": "sa", "Solomon Islands": "sb", 
            "Seychelles": "sc", "Sudan": "sd", "Sweden": "se", "Singapore": "sg" 
        }
        return country_dict.get(country_name, "").upper()
    
    def extract_domainProvider(domain):
        free_domains = read_free_domains(free_domains_file)
        provider = 'free' if domain in free_domains else 'pro' if domain else ""
        return provider
    
    # If password is clear extract password stats (structure, length, complexity)
    @staticmethod
    def get_passwordstats(password):
        stats = PasswordStats(password)

        # Define password strength levels
        strength_levels = [
            (0.2, "very weak"),
            (0.4, "weak"),
            (0.6, "medium"),
            (0.8, "strong"),
            (1.0, "very strong")
        ]

        # Determine strength
        strength = next(label for threshold, label in strength_levels if stats.strength() < threshold)

        # Build structure using list comprehension
        structure_mapping = {
            'l': stats.letters_lowercase > 0,
            'u': stats.letters_uppercase > 0,
            'd': stats.numbers > 0,
            's': stats.special_characters > 0
        }
        structure = ''.join(key for key, present in structure_mapping.items() if present)

        # Return password statistics
        return {
            'password_length': stats.length,
            'password_strength': strength,
            'password_structure': structure
        }
    @staticmethod
    def parse_gender(gender):
        g = str(gender).lower()
        if g in ['f', 'female', '0', 'femme', 'woman']:
            return 'female'
        elif g in ['m', 'male', '1', 'homme', 'man']:
            return 'male'
        else:
            return ''



# country, address = InfoParser.get_geoip('109.190.0.0')
# print(country)
# print(address)
    
date =  InfoParser.transform_date('Feb 3, 2020 ')
print(date)
hashtype = InfoParser.extract_hashtype('8f1bdc2e0a0a572ca453bebdbea03e4f"')
print(hashtype)
# print('cTL8oNJ02a9effa22e700eafd46f784e4c8b9011'[0:8])
