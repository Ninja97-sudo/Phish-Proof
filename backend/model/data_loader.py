import pandas as pd
import os
import requests
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)

class DatasetLoader:
    """Load and prepare training data from various sources"""
    
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
    
    def load_from_csv(self, filepath, url_column='url', label_column='label'):
        """Load data from a CSV file"""
        try:
            df = pd.read_csv(filepath)
            
            # Validate required columns
            if url_column not in df.columns:
                raise ValueError(f"URL column '{url_column}' not found in CSV")
            if label_column not in df.columns:
                raise ValueError(f"Label column '{label_column}' not found in CSV")
            
            # Clean and validate URLs
            df = self._clean_urls(df, url_column)
            
            logger.info(f"Loaded {len(df)} URLs from {filepath}")
            return df
            
        except Exception as e:
            logger.error(f"Error loading CSV file {filepath}: {e}")
            return None
    
    def load_phish_tank_sample(self):
        """Load sample data from PhishTank (you would need API key for full access)"""
        # This is a sample implementation - you'd need PhishTank API access
        sample_phishing_urls = [
            # These are example URLs - replace with real PhishTank data
            'http://secure-paypal-verification.badsite.com',
            'https://amazon-security-update.suspicious.tk',
            'http://192.168.1.100/banking/login',
            'https://microsoft-account-suspended.fake.ml',
            'http://apple-id-locked.verify.now.ga',
            'https://banking-security-alert.click.here.cf',
            'http://paypal-limitation-removal.urgent.tk',
            'https://account-verification-required.now.ml',
            'http://your-account-suspended.click-here.ga',
            'https://security-alert-immediate-action.cf',
            'http://unusual-activity-detected.verify.tk',
            'https://confirm-identity-now.banking.ml',
            'http://account-limited-verify-immediately.ga',
            'https://suspended-reactivate-account.cf',
            'http://security-breach-update-info.tk'
        ]
        
        phishing_df = pd.DataFrame({
            'url': sample_phishing_urls,
            'label': [1] * len(sample_phishing_urls)  # 1 = phishing
        })
        
        return phishing_df
    
    def load_legitimate_urls(self):
        """Load legitimate URLs from various sources"""
        legitimate_urls = [
            # Major websites
            'https://www.google.com',
            'https://www.wikipedia.org',
            'https://www.github.com',
            'https://stackoverflow.com',
            'https://www.python.org',
            'https://www.microsoft.com',
            'https://www.amazon.com',
            'https://www.facebook.com',
            'https://www.twitter.com',
            'https://www.linkedin.com',
            'https://www.youtube.com',
            'https://www.reddit.com',
            'https://www.netflix.com',
            'https://www.paypal.com',
            'https://www.apple.com',
            
            # Authentication URLs
            'https://login.microsoftonline.com',
            'https://login.microsoftonline.com/common/oauth2/v2.0/authorize',
            'https://accounts.google.com',
            'https://accounts.google.com/signin',
            'https://login.live.com',
            'https://login.yahoo.com',
            'https://github.com/login',
            'https://twitter.com/i/flow/login',
            'https://www.facebook.com/login',
            'https://www.linkedin.com/login',
            'https://www.amazon.com/ap/signin',
            'https://www.paypal.com/signin',
            'https://id.apple.com',
            'https://secure.office.com',
            
            # Additional legitimate sites
            'https://www.ebay.com',
            'https://www.spotify.com',
            'https://www.instagram.com',
            'https://www.whatsapp.com',
            'https://www.skype.com',
            'https://www.dropbox.com',
            'https://www.slack.com',
            'https://www.zoom.us',
            'https://www.discord.com',
            'https://www.twitch.tv',
            'https://www.steam.com',
            'https://www.blizzard.com',
            'https://www.riotgames.com',
            'https://www.epicgames.com',
            'https://www.origin.com',
            'https://www.uplay.com',
            'https://www.gog.com',
            'https://www.humblebundle.com',
            'https://www.itch.io',
            'https://www.gamejolt.com',
            'https://www.indiegala.com'
        ]
        
        legitimate_df = pd.DataFrame({
            'url': legitimate_urls,
            'label': [0] * len(legitimate_urls)  # 0 = legitimate
        })
        
        return legitimate_df
    
    def load_combined_dataset(self):
        """Load and combine legitimate and phishing datasets"""
        try:
            # Load legitimate URLs
            legitimate_df = self.load_legitimate_urls()
            
            # Load phishing URLs (replace with real dataset)
            phishing_df = self.load_phish_tank_sample()
            
            # Combine datasets
            combined_df = pd.concat([legitimate_df, phishing_df], ignore_index=True)
            
            # Shuffle the data
            combined_df = combined_df.sample(frac=1, random_state=42).reset_index(drop=True)
            
            logger.info(f"Combined dataset: {len(legitimate_df)} legitimate + {len(phishing_df)} phishing = {len(combined_df)} total")
            
            return combined_df
            
        except Exception as e:
            logger.error(f"Error loading combined dataset: {e}")
            return None
    
    def load_from_url(self, url, url_column='url', label_column='label'):
        """Load dataset from a remote URL (CSV file)"""
        try:
            response = requests.get(url)
            response.raise_for_status()
            
            # Save to temporary file
            temp_file = os.path.join(self.data_dir, 'temp_dataset.csv')
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            # Load using CSV loader
            df = self.load_from_csv(temp_file, url_column, label_column)
            
            # Clean up temp file
            os.remove(temp_file)
            
            return df
            
        except Exception as e:
            logger.error(f"Error loading dataset from URL {url}: {e}")
            return None
    
    def _clean_urls(self, df, url_column):
        """Clean and validate URLs in the dataset"""
        # Remove rows with invalid URLs
        df = df.dropna(subset=[url_column])
        
        # Ensure URLs have protocol
        def add_protocol(url):
            if pd.isna(url):
                return url
            url = str(url).strip()
            if not url.startswith(('http://', 'https://')):
                return 'https://' + url
            return url
        
        df[url_column] = df[url_column].apply(add_protocol)
        
        # Remove invalid URLs
        def is_valid_url(url):
            try:
                result = urlparse(url)
                return all([result.scheme, result.netloc])
            except:
                return False
        
        df = df[df[url_column].apply(is_valid_url)]
        
        return df
    
    def save_dataset(self, df, filename):
        """Save dataset to CSV file"""
        try:
            filepath = os.path.join(self.data_dir, filename)
            df.to_csv(filepath, index=False)
            logger.info(f"Dataset saved to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error saving dataset: {e}")
            return None

# Example usage functions
def load_sample_datasets():
    """Load sample datasets for testing"""
    loader = DatasetLoader()
    
    # Load combined dataset
    combined_df = loader.load_combined_dataset()
    
    if combined_df is not None:
        # Save for future use
        loader.save_dataset(combined_df, 'sample_dataset.csv')
        return combined_df
    
    return None

if __name__ == "__main__":
    # Test the data loader
    print("Testing DatasetLoader...")
    
    loader = DatasetLoader()
    df = loader.load_combined_dataset()
    
    if df is not None:
        print(f"Loaded dataset with {len(df)} URLs")
        print(f"Legitimate URLs: {len(df[df['label'] == 0])}")
        print(f"Phishing URLs: {len(df[df['label'] == 1])}")
        
        # Save the dataset
        loader.save_dataset(df, 'training_dataset.csv')
    else:
        print("Failed to load dataset") 