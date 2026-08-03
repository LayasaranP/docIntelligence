import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s %(levelname)s [%(name)s:%(lineno)d] - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler("app.log", mode='a'),
        logging.StreamHandler() 
    ]
)

doc_intelligence_logger = logging.getLogger("doc_intelligence")
