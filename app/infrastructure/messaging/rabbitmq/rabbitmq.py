import aio_pika
import json
from app.domain.interfaces.broker_interface import MessageBrokerInterface


class RabbitPublisher(MessageBrokerInterface):
    def __init__(self,url:str):
        self.url=url
        self.connection = None
        self.channel = None
    
    async def start(self):
        self.connection = await aio_pika.connect_robust(self.url)
        self.channel = await self.connection.channel()

    async def stop(self):
        if self.connection:
            await self.connection.close()

    async def publish(self,topic:str,message:dict):
        await self.channel.default_exchange.publish(
            aio_pika.Message(
            body=json.dumps(message).encode()
        ),routing_key=topic)
    
    async def consume(self, topic: str, handler):
        print('starting consumer')

        queue = await self.channel.declare_queue(
            topic,
            durable=True
        )
        
        print(f'listening on queue: {topic}')

        async with queue.iterator() as queue_iter:
            print(type(queue))
            print(queue.iterator())
            async for message in queue_iter:
                print('message received')
                async with message.process():
                    data = json.loads(message.body.decode())
                    print(data)   
                    await handler(data) 
