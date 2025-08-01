import heapq
import time


class Scheduler:

    def __init__(self):
        self.queue=[]

    def add(self,timestamp,url,priority):

        heapq.heappush(self.queue,(timestamp,priority,url))

    def pop(self):

        if self.queue:

            return heapq.heappop(self.queue)
        
        return None

    def peek(self):

        return self.queue[0][0] if self.queue else None