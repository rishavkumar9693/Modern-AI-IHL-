import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time

def scrape_top5_moneycontrol_news():
    """
    Scrape top 5 news headlines from Moneycontrol website
    """
    
    # URL of Moneycontrol homepage
    url = "https://www.moneycontrol.com/"
    
    # Headers to mimic a real browser request
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Connection': 'keep-alive',
    }
    
    try:
        print(" Fetching news from Moneycontrol...")
        
        # Send GET request
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # List to store top 5 news
        top_news = []
        headlines_found = set()
        
        # Multiple selectors to find news headlines
        news_selectors = [
            'h2 a',
            'h3 a', 
            '.news_lhs a',
            '.FL a',
            'a[href*="/news/"]',
            '.topnews a'
        ]
        
        print("Extracting headlines...")
        
        for selector in news_selectors:
            if len(top_news) >= 5:
                break
                
            headlines = soup.select(selector)
            
            for headline in headlines:
                if len(top_news) >= 5:
                    break
                    
                if headline and headline.get_text(strip=True):
                    title = headline.get_text(strip=True)
                    link = headline.get('href', '')
                    
                    # Make link absolute if relative
                    if link and not link.startswith('http'):
                        if link.startswith('/'):
                            link = 'https://www.moneycontrol.com' + link
                        else:
                            link = 'https://www.moneycontrol.com/' + link
                    
                    # Filter for business/market related news and avoid duplicates
                    if (title not in headlines_found and 
                        len(title) > 15 and 
                        not any(skip_word in title.lower() for skip_word in ['advertisement', 'ad:', 'sponsored']) and
                        any(keyword in title.lower() for keyword in ['stock', 'market', 'share', 'nse', 'bse', 'sensex', 'nifty', 'ipo', 'business', 'economy', 'finance', 'company', 'rupee', 'investment', 'trading', 'profit', 'revenue', 'earnings'])):
                        
                        headlines_found.add(title)
                        top_news.append({
                            'rank': len(top_news) + 1,
                            'headline': title,
                            'link': link,
                            'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        })
        
        return top_news
        
    except requests.RequestException as e:
        print(f" Network Error: {e}")
        return []
    except Exception as e:
        print(f" Parsing Error: {e}")
        return []

def display_top5_news(news_list):
    """
    Display top 5 news in a clean format
    """
    if not news_list:
        print(" No news found or error occurred during scraping.")
        return
    
    print(f"\n{'='*80}")
    print(f" TOP {len(news_list)} BUSINESS NEWS HEADLINES - MONEYCONTROL")
    print(f" Scraped on: {datetime.now().strftime('%A, %B %d, %Y at %I:%M %p')}")
    print(f"{'='*80}")
    
    for news in news_list:
        print(f"\n{news['rank']}. {news['headline']}")
        print(f"    {news['link']}")
        print(f"    {news['scraped_at']}")
        print("-" * 80)

def save_top5_news(news_list):
    """
    Save top 5 news to a text file
    """
    if not news_list:
        return False
    
    filename = f"top5_moneycontrol_news_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("TOP 5 MONEYCONTROL NEWS HEADLINES\n")
            f.write("=" * 50 + "\n")
            f.write(f"Scraped on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            for news in news_list:
                f.write(f"{news['rank']}. {news['headline']}\n")
                f.write(f"   Link: {news['link']}\n")
                f.write(f"   Time: {news['scraped_at']}\n")
                f.write("-" * 50 + "\n")
        
        print(f" News saved to: {filename}")
        return True
        
    except Exception as e:
        print(f" Error saving file: {e}")
        return False

def main():
    """
    Main function to scrape and display top 5 news
    """
    print(" Starting Top 5 Moneycontrol News Scraper...")
    print("-" * 50)
    
    # Scrape top 5 news
    top5_news = scrape_top5_moneycontrol_news()
    
    if top5_news:
        # Display news
        display_top5_news(top5_news)
        
        # Ask if user wants to save
        save_choice = input("\n Save news to file? (y/n): ").lower().strip()
        if save_choice == 'y':
            save_top5_news(top5_news)
        
        print("\n Scraping completed successfully!")
        
    else:
        print("\n Failed to scrape news. Please check:")
        print("   • Internet connection")
        print("   • Website accessibility")
        print("   • Try running the script again")

if __name__ == "__main__":
    main()
