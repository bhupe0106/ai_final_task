from types import SimpleNamespace
from agent import build_agent
class FakeLLM:
    def __init__(self,answers): self.answers=iter(answers)
    def invoke(self,messages): return SimpleNamespace(content=next(self.answers))
def test_retry():
    llm=FakeLLM(['SELECT nonexistent FROM orders','SELECT COUNT(*) FROM orders','There are 150 orders.'])
    result=build_agent(llm).invoke({'question':'How many orders?','history':[]})
    assert result['attempts']==2 and result['result']['rows']==[[150]]
def test_refusal():
    result=build_agent(FakeLLM(['REFUSE'])).invoke({'question':'Delete orders','history':[]})
    assert not result['result']
