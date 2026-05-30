from agents.researcher import ResearchAgent
from agents.summarizer import SummarizerAgent
from agents.writer import WriterAgent
from shared.logger import Logger


class ManagerAgent:

    def __init__(self):

        self.log = Logger.get("research.manager")
        self.researcher = ResearchAgent()
        self.summarizer = SummarizerAgent()
        self.writer = WriterAgent()

    def execute(self, topic):

        self.log.info("Manager: dispatching topic '%s'", topic)

        research = self.researcher.run(topic)
        self.log.info("Manager: research stage done (%d chars)", len(research))

        summary = self.summarizer.run(research)
        self.log.info("Manager: summary stage done (%d chars)", len(summary))

        final_doc = self.writer.run(summary)
        self.log.info("Manager: writer stage done (%d chars)", len(final_doc))

        return final_doc
