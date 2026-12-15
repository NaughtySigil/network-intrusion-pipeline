from logger import logger

logger.warning("Controlled failure test initiated.")

raise RuntimeError(
    "Intentional failure for pipeline quality assurance."
)