import logging


class Logger:

    @staticmethod
    def get(name: str, level: int = logging.INFO) -> logging.Logger:

        logger = logging.getLogger(name)

        if not logger.handlers:

            handler = logging.StreamHandler()

            handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
                )
            )

            logger.addHandler(handler)
            logger.setLevel(level)
            logger.propagate = False

        return logger
