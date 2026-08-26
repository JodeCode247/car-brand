from abc import ABC,abstractmethod 
from typing import Callable

class MessageBrokerInterface(ABC):

    @abstractmethod
    async def start(self):
        pass

    @abstractmethod
    async def stop(self):
        pass

    @abstractmethod
    async def publish(self,topic:str,message:dict):
        pass

    @abstractmethod
    async def consume(self,topic:str,handler:Callable):
        pass