from app.infrastructure.factory.broker_factory import BrokerFactory

class MessageBroker:
    def __init__(self,broker_type:str):
        self.broker = BrokerFactory.create(broker_type)
    
    async def start(self):
        await self.broker.start()
    
    async def stop(self):
        await self.broker.stop()

    async def publish(self,topic:str,message:dict):
        await self.broker.publish(topic,message)
    
    async def consume(self,topic:str,handler):
        await self.broker.consume(topic,handler)

