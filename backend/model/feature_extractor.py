import re
import urllib.parse
import tldextract
import numpy as np

class URLFeatureExtractor:
    """Extract features from URLs for phishing detection"""
    
    def __init__(self):
        # Suspicious keywords commonly found in phishing URLs
        # Removed legitimate authentication keywords that appear in legitimate URLs
        self.suspicious_keywords = [
            'suspended', 'limited', 'unusual', 'click', 'verify-now',
            'account-suspended', 'security-alert', 'immediate-action',
            'confirm-identity', 'reactivate-account', 'breach-update',
            'verification-required', 'limitation-removal', 'urgent',
            'unusual-activity', 'security-breach', 'locked', 'verify'
        ]
        
        # Whitelist of legitimate domains that should be trusted
        self.legitimate_domains = [
            'microsoft.com', 'login.microsoftonline.com', 'accounts.google.com',
            'github.com', 'facebook.com', 'twitter.com', 'linkedin.com',
            'amazon.com', 'paypal.com', 'apple.com', 'yahoo.com',
            'live.com', 'office.com', 'outlook.com', 'google.com'
        ]
    
    def extract_features(self, url):
        """Extract all features from a URL"""
        try:
            features = []
            
            # Basic URL properties
            features.extend(self._basic_features(url))
            
            # Domain-based features
            features.extend(self._domain_features(url))
            
            # Character-based features
            features.extend(self._character_features(url))
            
            # Suspicious patterns
            features.extend(self._suspicious_patterns(url))
            
            return np.array(features)
        
        except Exception as e:
            # Return default features if extraction fails
            return np.zeros(20)  # Adjust based on total feature count
    
    def _basic_features(self, url):
        """Extract basic URL features"""
        features = []
        
        # URL length
        features.append(len(url))
        
        # Number of dots
        features.append(url.count('.'))
        
        # Number of slashes
        features.append(url.count('/'))
        
        # Number of hyphens
        features.append(url.count('-'))
        
        # Number of underscores
        features.append(url.count('_'))
        
        return features
    
    def _domain_features(self, url):
        """Extract domain-related features"""
        features = []
        
        try:
            extracted = tldextract.extract(url)
            domain = extracted.domain
            subdomain = extracted.subdomain
            
            # Domain length
            features.append(len(domain) if domain else 0)
            
            # Subdomain count
            features.append(len(subdomain.split('.')) if subdomain else 0)
            
            # Has subdomain
            features.append(1 if subdomain else 0)
            
            # Domain contains digits
            features.append(1 if re.search(r'\d', domain) else 0)
            
            # Domain contains hyphens
            features.append(1 if '-' in domain else 0)
            
        except:
            features.extend([0, 0, 0, 0, 0])
        
        return features
    
    def _character_features(self, url):
        """Extract character-based features"""
        features = []
        
        # Number of digits
        features.append(len(re.findall(r'\d', url)))
        
        # Number of special characters
        special_chars = re.findall(r'[!@#$%^&*()+=\[\]{}|;:,.<>?]', url)
        features.append(len(special_chars))
        
        # Has HTTPS
        features.append(1 if url.startswith('https://') else 0)
        
        # Has IP address instead of domain
        ip_pattern = r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'
        features.append(1 if re.search(ip_pattern, url) else 0)
        
        return features
    
    def _suspicious_patterns(self, url):
        """Check for suspicious patterns"""
        features = []
        
        # Contains suspicious keywords
        url_lower = url.lower()
        suspicious_count = sum(1 for keyword in self.suspicious_keywords 
                             if keyword in url_lower)
        features.append(suspicious_count)
        
        # URL shortening services
        shortening_services = ['bit.ly', 'tinyurl', 't.co', 'short.link', 'ow.ly']
        features.append(1 if any(service in url_lower for service in shortening_services) else 0)
        
        # Suspicious TLD patterns
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf']
        features.append(1 if any(tld in url_lower for tld in suspicious_tlds) else 0)
        
        # Check if domain is in legitimate whitelist
        try:
            extracted = tldextract.extract(url)
            domain = f"{extracted.domain}.{extracted.suffix}"
            if extracted.subdomain:
                full_domain = f"{extracted.subdomain}.{domain}"
            else:
                full_domain = domain
            features.append(1 if full_domain in self.legitimate_domains else 0)
        except:
            features.append(0)
        
        return features
    
    def get_feature_names(self):
        """Return feature names for model interpretability"""
        return [
            'url_length', 'dot_count', 'slash_count', 'hyphen_count', 'underscore_count',
            'domain_length', 'subdomain_count', 'has_subdomain', 'domain_has_digits', 
            'domain_has_hyphens', 'digit_count', 'special_char_count', 'has_https',
            'has_ip_address', 'suspicious_keyword_count', 'has_url_shortener', 
            'suspicious_tld', 'is_legitimate_domain'
        ] 