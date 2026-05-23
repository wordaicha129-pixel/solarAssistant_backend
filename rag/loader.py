import os
from langchain.schema import Document

def load_documents():

    documents = []

    data_path = "data"

    for file in os.listdir(data_path):

        if file.endswith(".md"):

            with open(
                os.path.join(data_path, file),
                "r",
                encoding="utf-8"
            ) as f:

                text = f.read()

                documents.append(
                    Document(
                        page_content=text,
                        metadata={"source": file}
                    )
                )

    return documents