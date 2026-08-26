from aiokafka import AIOKafkaProducer ,AIOKafkaConsumer
import json
from app.domain.interfaces.broker_interface import MessageBrokerInterface


class KafkaProducer(MessageBrokerInterface):
    def __init__(self,bootstrap_servers:str):
        self.bootstrap_servers=bootstrap_servers
        self.producer=None
    
    async def start(self):
        self.producer=AIOKafkaProducer(
            bootstrap_servers=self.bootstrap_servers
            )
        await self.producer.start()
    
    async def stop(self):
        if self.producer:
            await self.producer.stop()
    
    async def publish(self,
                      topic:str,
                      message:dict
                      ):     
        if not self.producer:
            raise Exception("Producer not started")
        await self.producer.send_and_wait(topic,json.dumps(message).encode())

    async def consume(self,topic:str,handler):
        consumer = AIOKafkaConsumer(
            topic,bootstrap_servers=self.bootstrap_servers,
            group_id='default-group'
        )
        await consumer.start()
        try:
            async for message in consumer:
                data = json.loads(
                    message.value
                )
                await handler(data)
        finally:
            await consumer.stop()