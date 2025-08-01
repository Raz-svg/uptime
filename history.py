from collections import deque

class SiteHistory:

    def __init__(self,maxlen=5):

        self.history={}

    def update(self,url,status):
        
        if url not in self.history:
            self.history[url]=deque(maxlen=5)
        self.history[url].append(status)

    def is_unstable(self, url):
        h = self.history.get(url, [])
        return h.count(False) >= 3