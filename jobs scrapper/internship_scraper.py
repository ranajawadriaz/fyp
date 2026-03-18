"""
Lahore Internships Scraper
Extracts internship listings from multiple job websites
"""

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
from datetime import datetime
import re

class InternshipScraper:
    def __init__(self):
        self.results = []
        self.setup_selenium()
        
    def setup_selenium(self):
        """Setup Chrome WebDriver with options"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✓ Chrome WebDriver initialized successfully")
        except Exception as e:
            print(f"✗ Error initializing Chrome WebDriver: {e}")
            print("Make sure you have Chrome and ChromeDriver installed")
            self.driver = None
    
    def scrape_indeed(self):
        """Scrape Indeed for Lahore internships"""
        print("\n[Indeed] Starting scrape...")
        
        if not self.driver:
            print("✗ WebDriver not available, skipping Indeed")
            return
        
        try:
            url = "https://pk.indeed.com/jobs?q=internship&l=Lahore&sort=date"
            self.driver.get(url)
            time.sleep(6)
            
            # Scroll to load jobs
            self.driver.execute_script("window.scrollTo(0, 800);")
            time.sleep(2)
            
            # Get page source and parse with BeautifulSoup as backup
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Try Selenium first
            jobs = []
            try:
                jobs = self.driver.find_elements(By.CSS_SELECTOR, "div.slider_container div.job_seen_beacon, td.resultContent")
            except:
                pass
            
            print(f"✓ Found {len(jobs)} job listings on Indeed (Selenium)")
            
            # If Selenium fails, use BeautifulSoup
            if len(jobs) == 0:
                job_cards = soup.find_all('div', class_='job_seen_beacon') + soup.find_all('td', class_='resultContent')
                print(f"✓ Found {len(job_cards)} job listings on Indeed (BeautifulSoup)")
                
                for job_card in job_cards[:20]:
                    try:
                        title_tag = job_card.find('h2', class_='jobTitle')
                        if not title_tag:
                            title_tag = job_card.find('span', attrs={'title': True})
                        
                        title = title_tag.get_text(strip=True) if title_tag else None
                        if not title or title.lower() == 'new':
                            continue
                        
                        company_tag = job_card.find('span', attrs={'data-testid': 'company-name'})
                        company = company_tag.get_text(strip=True) if company_tag else "N/A"
                        
                        location_tag = job_card.find('div', attrs={'data-testid': 'text-location'})
                        location = location_tag.get_text(strip=True) if location_tag else "Lahore"
                        
                        link_tag = job_card.find('a', class_='jcs-JobTitle')
                        if not link_tag:
                            link_tag = job_card.find('a', href=True)
                        
                        job_link = ""
                        if link_tag and link_tag.get('href'):
                            job_link = link_tag['href']
                            if not job_link.startswith('http'):
                                job_link = "https://pk.indeed.com" + job_link
                        
                        snippet_tag = job_card.find('div', class_='job-snippet')
                        snippet = snippet_tag.get_text(strip=True) if snippet_tag else "No description available"
                        
                        self.results.append({
                            'source': 'Indeed',
                            'title': title,
                            'company': company,
                            'location': location,
                            'description': snippet[:300],
                            'link': job_link
                        })
                    except Exception as e:
                        continue
            else:
                # Process Selenium results
                for job in jobs[:20]:
                    try:
                        title = ""
                        for selector in ["h2.jobTitle span", "h2 span[title]", "span[title]"]:
                            try:
                                title_elem = job.find_element(By.CSS_SELECTOR, selector)
                                title = title_elem.text.strip()
                                if title and title.lower() != "new":
                                    break
                            except:
                                continue
                        
                        if not title:
                            continue
                        
                        company = "N/A"
                        try:
                            company_elem = job.find_element(By.CSS_SELECTOR, "span[data-testid='company-name']")
                            company = company_elem.text.strip()
                        except:
                            pass
                        
                        location = "Lahore"
                        try:
                            location_elem = job.find_element(By.CSS_SELECTOR, "div[data-testid='text-location']")
                            location = location_elem.text.strip()
                        except:
                            pass
                        
                        job_link = ""
                        try:
                            link_elem = job.find_element(By.CSS_SELECTOR, "a[href*='/rc/clk'], a[href*='/viewjob']")
                            job_link = link_elem.get_attribute("href")
                        except:
                            pass
                        
                        snippet = "No description available"
                        try:
                            snippet_elem = job.find_element(By.CLASS_NAME, "job-snippet")
                            snippet = snippet_elem.text.strip()
                        except:
                            pass
                        
                        self.results.append({
                            'source': 'Indeed',
                            'title': title,
                            'company': company,
                            'location': location,
                            'description': snippet[:300],
                            'link': job_link
                        })
                    except Exception as e:
                        continue
            
            print(f"✓ Successfully scraped {len([r for r in self.results if r['source'] == 'Indeed'])} jobs from Indeed")
            
        except Exception as e:
            print(f"✗ Error scraping Indeed: {e}")
    
    def scrape_rozee(self):
        """Scrape Rozee.pk for Lahore internships using Selenium"""
        print("\n[Rozee.pk] Starting scrape...")
        
        if not self.driver:
            print("✗ WebDriver not available, skipping Rozee.pk")
            return
        
        try:
            url = "https://www.rozee.pk/job/jsearch/q/internship/l/lahore"
            self.driver.get(url)
            time.sleep(5)
            
            # Wait for job listings to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.job, li.job, div[class*='job']"))
                )
            except:
                pass
            
            # Try different selectors
            jobs = []
            selectors = [
                "div.job",
                "li.job",
                "div[class*='job-card']",
                "div[class*='listing']",
                "article"
            ]
            
            for selector in selectors:
                jobs = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if len(jobs) > 0:
                    break
            
            print(f"✓ Found {len(jobs)} job listings on Rozee.pk")
            
            # Process ALL jobs found, not just 15
            for job in jobs[:25]:  # Increased limit
                try:
                    # Get title - try multiple approaches
                    title = ""
                    for tag in ['h2', 'h3', 'h4', 'h5']:
                        try:
                            title_elem = job.find_element(By.TAG_NAME, tag)
                            title = title_elem.text.strip()
                            if title and len(title) > 3:
                                break
                        except:
                            continue
                    
                    # If still no title, try anchor tags
                    if not title:
                        try:
                            title_elem = job.find_element(By.CSS_SELECTOR, "a[class*='title'], a[class*='job']")
                            title = title_elem.text.strip()
                        except:
                            pass
                    
                    if not title or len(title) < 3:
                        continue
                    
                    # Get company
                    company = "N/A"
                    try:
                        company_elem = job.find_element(By.CSS_SELECTOR, "span[class*='company'], div[class*='company']")
                        company = company_elem.text.strip()
                    except:
                        pass
                    
                    # Get location
                    location = "Lahore"
                    try:
                        location_elem = job.find_element(By.CSS_SELECTOR, "span[class*='location'], div[class*='location']")
                        location = location_elem.text.strip()
                    except:
                        pass
                    
                    # Get link
                    job_link = ""
                    try:
                        link_elem = job.find_element(By.TAG_NAME, "a")
                        job_link = link_elem.get_attribute("href")
                        if job_link and not job_link.startswith('http'):
                            job_link = "https://www.rozee.pk" + job_link
                    except:
                        pass
                    
                    # Get description
                    description = "No description available"
                    try:
                        desc_elem = job.find_element(By.CSS_SELECTOR, "p, div[class*='desc']")
                        description = desc_elem.text.strip()[:200]
                    except:
                        pass
                    
                    self.results.append({
                        'source': 'Rozee.pk',
                        'title': title,
                        'company': company,
                        'location': location,
                        'description': description,
                        'link': job_link
                    })
                    
                except Exception as e:
                    continue
            
            print(f"✓ Successfully scraped {len([r for r in self.results if r['source'] == 'Rozee.pk'])} jobs from Rozee.pk")
            
        except Exception as e:
            print(f"✗ Error scraping Rozee.pk: {e}")
    
    def scrape_bayrozgar(self):
        """Scrape Bayrozgar.com for Lahore internships"""
        print("\n[Bayrozgar] Starting scrape...")
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            url = "https://www.bayrozgar.com/jobs/internship-jobs-in-lahore/"
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find job listings
                job_cards = soup.find_all('div', class_='job-listing')
                if not job_cards:
                    job_cards = soup.find_all('div', class_='job')
                if not job_cards:
                    job_cards = soup.find_all('article')
                
                print(f"✓ Found {len(job_cards)} job listings on Bayrozgar")
                
                for job in job_cards[:20]:
                    try:
                        title_elem = job.find(['h2', 'h3', 'h4'])
                        if not title_elem:
                            continue
                        
                        title = title_elem.text.strip()
                        
                        company_elem = job.find('span', class_='company') or job.find('div', class_='company')
                        company = company_elem.text.strip() if company_elem else "N/A"
                        
                        location = "Lahore"
                        
                        link_elem = job.find('a', href=True)
                        job_link = link_elem['href'] if link_elem else ""
                        if job_link and not job_link.startswith('http'):
                            job_link = "https://www.bayrozgar.com" + job_link
                        
                        desc_elem = job.find('p') or job.find('div', class_='description')
                        description = desc_elem.text.strip()[:300] if desc_elem else "No description available"
                        
                        if title:
                            self.results.append({
                                'source': 'Bayrozgar',
                                'title': title,
                                'company': company,
                                'location': location,
                                'description': description,
                                'link': job_link
                            })
                    except:
                        continue
                
                print(f"✓ Successfully scraped {len([r for r in self.results if r['source'] == 'Bayrozgar'])} jobs from Bayrozgar")
            else:
                print(f"✗ Failed to access Bayrozgar (Status: {response.status_code})")
                
        except Exception as e:
            print(f"✗ Error scraping Bayrozgar: {e}")
    
    def scrape_olx(self):
        """Scrape OLX Pakistan for Lahore internships"""
        print("\n[OLX] Starting scrape...")
        
        if not self.driver:
            print("✗ WebDriver not available, skipping OLX")
            return
        
        try:
            url = "https://www.olx.com.pk/lahore/jobs/internships_c450"
            self.driver.get(url)
            time.sleep(5)
            
            # Scroll to load more
            self.driver.execute_script("window.scrollTo(0, 1000);")
            time.sleep(2)
            
            # Get page source for BeautifulSoup parsing
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            job_cards = soup.find_all('li', attrs={'data-aut-id': 'itemBox'})
            if not job_cards:
                job_cards = soup.find_all('li', class_=lambda x: x and 'EIR5N' in str(x))
            
            print(f"✓ Found {len(job_cards)} job listings on OLX")
            
            for job in job_cards[:20]:
                try:
                    # Get title
                    title_elem = job.find('span', attrs={'data-aut-id': 'itemTitle'})
                    if not title_elem:
                        title_elem = job.find('span', class_=lambda x: x and 'title' in str(x).lower())
                    
                    title = title_elem.text.strip() if title_elem else None
                    if not title:
                        continue
                    
                    # Get link
                    link_elem = job.find('a', href=True)
                    job_link = link_elem['href'] if link_elem else ""
                    if job_link and not job_link.startswith('http'):
                        job_link = "https://www.olx.com.pk" + job_link
                    
                    # Get price/salary if available
                    price_elem = job.find('span', attrs={'data-aut-id': 'itemPrice'})
                    price = price_elem.text.strip() if price_elem else ""
                    
                    description = f"Salary: {price}" if price else "Check listing for details"
                    
                    # Location
                    location_elem = job.find('span', attrs={'data-aut-id': 'item-location'})
                    location = location_elem.text.strip() if location_elem else "Lahore"
                    
                    self.results.append({
                        'source': 'OLX',
                        'title': title,
                        'company': 'Various Employers',
                        'location': location,
                        'description': description,
                        'link': job_link
                    })
                except:
                    continue
            
            print(f"✓ Successfully scraped {len([r for r in self.results if r['source'] == 'OLX'])} jobs from OLX")
            
        except Exception as e:
            print(f"✗ Error scraping OLX: {e}")
    
    def scrape_careers360(self):
        """Scrape Careers360 for internships"""
        print("\n[Careers360] Starting scrape...")
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            url = "https://careers360.com.pk/jobs/?q=internship&l=Lahore"
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                job_cards = soup.find_all('div', class_='job-item') or soup.find_all('article', class_='job')
                
                print(f"✓ Found {len(job_cards)} job listings on Careers360")
                
                for job in job_cards[:15]:
                    try:
                        title_elem = job.find(['h2', 'h3', 'h4'])
                        title = title_elem.text.strip() if title_elem else None
                        
                        if not title:
                            continue
                        
                        company_elem = job.find('span', class_='company') or job.find('div', class_='company')
                        company = company_elem.text.strip() if company_elem else "N/A"
                        
                        link_elem = job.find('a', href=True)
                        job_link = link_elem['href'] if link_elem else ""
                        if job_link and not job_link.startswith('http'):
                            job_link = "https://careers360.com.pk" + job_link
                        
                        desc_elem = job.find('p', class_='description')
                        description = desc_elem.text.strip()[:300] if desc_elem else "No description available"
                        
                        self.results.append({
                            'source': 'Careers360',
                            'title': title,
                            'company': company,
                            'location': 'Lahore',
                            'description': description,
                            'link': job_link
                        })
                    except:
                        continue
                
                print(f"✓ Successfully scraped {len([r for r in self.results if r['source'] == 'Careers360'])} jobs from Careers360")
            
        except Exception as e:
            print(f"✗ Error scraping Careers360: {e}")
    
    def save_to_file(self, filename="lahore_internships.txt"):
        """Save results to a text file"""
        print(f"\n[Saving] Writing {len(self.results)} internships to {filename}...")
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write(f"LAHORE INTERNSHIPS - {datetime.now().strftime('%B %d, %Y')}\n")
                f.write(f"Total Listings Found: {len(self.results)}\n")
                f.write("=" * 80 + "\n\n")
                
                for idx, job in enumerate(self.results, 1):
                    f.write(f"{'=' * 80}\n")
                    f.write(f"LISTING #{idx}\n")
                    f.write(f"{'=' * 80}\n")
                    f.write(f"Source:      {job['source']}\n")
                    f.write(f"Title:       {job['title']}\n")
                    f.write(f"Company:     {job['company']}\n")
                    f.write(f"Location:    {job['location']}\n")
                    f.write(f"Description: {job['description']}\n")
                    f.write(f"Apply Link:  {job['link']}\n")
                    f.write("\n")
                
                f.write("=" * 80 + "\n")
                f.write("END OF LISTINGS\n")
                f.write("=" * 80 + "\n")
            
            print(f"✓ Successfully saved to {filename}")
            return True
            
        except Exception as e:
            print(f"✗ Error saving to file: {e}")
            return False
    
    def close(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            print("\n✓ WebDriver closed")

def main():
    print("=" * 80)
    print("LAHORE INTERNSHIPS SCRAPER")
    print("=" * 80)
    
    scraper = InternshipScraper()
    
    try:
        # Scrape from different sources
        scraper.scrape_indeed()
        scraper.scrape_rozee()
        scraper.scrape_olx()
        scraper.scrape_bayrozgar()
        scraper.scrape_careers360()
        
        # Save results
        if scraper.results:
            scraper.save_to_file()
            print(f"\n{'=' * 80}")
            print(f"✓ SCRAPING COMPLETE!")
            print(f"✓ Total internships found: {len(scraper.results)}")
            print(f"✓ Results saved to: lahore_internships.txt")
            print(f"{'=' * 80}")
        else:
            print("\n✗ No internships found. Please check your internet connection.")
    
    except KeyboardInterrupt:
        print("\n\n✗ Scraping interrupted by user")
    
    finally:
        scraper.close()

if __name__ == "__main__":
    main()
