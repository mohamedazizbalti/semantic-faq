from langchain.text_splitter import TextSplitter

class FAQSplitter(TextSplitter):
    def split_text(self, text: str):
        # your logic here
        chunks = text.split(" END_OF_CHUNK ") 
        return chunks
