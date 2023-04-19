# -*- coding: utf-8 -*-
import time

import requests

import lxml
from bs4 import BeautifulSoup

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import traceback

class LoginError(Exception):
  pass

class ChromeError(Exception):
  pass

class NotFoundElement(Exception):
  pass


class Browser:

  def __init__(self, name, url, login_configs):
    self.name = name
    self.login_url = url
    self.login_configs = login_configs
    self.session = requests.Session()
    self.driver = None
    self.user_agent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36'
    self.login()
    # self.get(url)

  def get_status(self, status):

    statuses = vars.STATUSES
    statuses_sorted = {}
    
    for k in sorted(statuses, key=len, reverse=True):
      statuses_sorted[k] = statuses[k]
    for key, value in statuses_sorted.items():
      if key in status:
        return value
    
    return 'UNDEFINED'


  def get_courier(self, courier):

    couriers = vars.COURIERS
    
    return couriers.get(courier, 'Etc')
  
  def interceptor(request):
    del request.headers['']


  def login(self):
    
    # print('options set')
    try:
      options = Options()
      options.add_argument('--headless')
      options.add_argument('--no-sandbox')
      options.add_argument('--single-process')
      options.add_argument('--disable-dev-shm-usage')
      options.add_argument(f'user-agent={self.user_agent}')
      options.add_argument('--start-maximized')
      options.add_argument('--incognito')
      options.add_argument('--disable-setuid-sandbox')
      options.add_argument('--disable-dev-shm-usage')
      options.add_argument('--disable-blink-features=AutomationControlled')
      
      service = Service(ChromeDriverManager().install())
      # print('service online')
      
      self.driver = webdriver.Chrome(service=service, options=options)
      # print('driver online')

      # Navigate to Login URL
      # print('fetch url')
      self.driver.get(self.login_url)
      by_selector = {'id': By.ID,
      'class_name': By.CLASS_NAME,
      'xpath': By.XPATH,
      'css_selector': By.CSS_SELECTOR,
      }
    except:
      print(traceback.format_exc())

    for config in self.login_configs:
      try:
        # print(f'applying config')
        if config['type'] == 'input':
          self.driver.execute_script(f'document.{config["selector"]}.value="{config["value"]}"')
        elif config['type'] == 'submit':
          select_by = by_selector[config['selector']]
          button = self.driver.find_element(select_by, config['selVal'])
          if config['method'] == 'click':
            button.click()
          elif config['method'] == 'return':
            button.send_keys(Keys.RETURN)
      except:
        print(traceback.format_exc())
      
      time.sleep(0.5)  # slow down to prevent automation detection

    # Wait to be navigated to a different page
    for i in range(3):
      if self.login_url not in self.driver.current_url:
        break
      time.sleep(1)
    
    if self.login_url in self.driver.current_url:
      raise LoginError(f'Did not navigate out of login page: {self.login_url}.')

    # Set Cookies
    for cookie in self.driver.get_cookies():
      self.session.cookies.set(cookie['name'], cookie['value'])
      # print(f'cookie fetched:{cookie}')


  def get(self, url):

    self.headers = {'User-Agent': self.user_agent,
               'Access-Control-Allow-Origin': '*',
               'Access-Control-Allow-Methods': 'GET,POST,PUT,PATCH,DELETE,OPTIONS',
               'Access-Control-Allow-Headers': 'X-CSRF-Token, Content-Type'}

    soup = None
    for i in range(3):
      try:

        response = self.session.get(url, headers=self.headers)
        
        if self.login_url in response.url:
          self.login()

        soup = BeautifulSoup(response.content, 'lxml')
        # print(soup)
      
        if soup is None:
          raise ChromeError(f'Unable to get webpage: "{url}".')
      except:
        pass
    
    return soup
  
  def sel_get(self, url):
    self.driver.get(url)
    page_source = self.driver.page_source
    soup = BeautifulSoup(page_source, 'lxml')
    
    return soup
