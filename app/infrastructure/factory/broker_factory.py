from app.infrastructure.messaging.kafka.publisher import KafkaProducer
from app.infrastructure.messaging.rabbitmq.publisher import RabbitPublisher
from app.core.config import settings

class BrokerFactory:
   
    @staticmethod
    def create(broker_type:str):

        brokers = {
            "kafka": KafkaProducer(bootstrap_servers=settings.BROKER_URL),
            "rabbitmq":RabbitPublisher(url=settings.BROKER_URL)
        }

        broker = brokers.get(broker_type)
        if not broker:
            return None
        return broker

        

            


