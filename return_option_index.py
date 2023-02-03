from bs4 import BeautifulSoup
import requests

def return_option_index(url):
    req = requests.get(url=url)
    bs = BeautifulSoup(req.content, 'html')
    

if __name__=="__main__":
    print()