from rank_bm25 import BM25Okapi
import pickle
import sys

sys.stdout.reconfigure(
    encoding="utf-8"
)


class BM25Retriever:

    def __init__(self):
        self.documents = []
        self.bm25 = None

    def build(self, documents):

        # Debug code
        print("=" * 80)
        print("BM25 BUILD RECEIVED SALE CHECK")
        print("=" * 80)

        for doc in documents:
            if (
                doc.metadata.get("class_name") == "Sale"
                and doc.metadata.get("tryton_model") == "sale.sale"
            ):
                print("SALE RECEIVED BY BM25 BUILD")
                print("Class:", doc.metadata.get("class_name"))
                print("Model:", doc.metadata.get("tryton_model"))
                print(
                    "Document Type:",
                    doc.metadata.get("document_type"),
                )

        self.documents = documents
        corpus = []

        for doc in documents:

            metadata_text = " ".join(
                str(value)
                for key, value in doc.metadata.items()
                if key in {
                    "module",
                    "tryton_model",
                    "python_type",
                    "type",
                    "base_classes",
                    "methods",
                }
            )

            searchable_text = (
                metadata_text
                + " "
                + doc.page_content
            )

            corpus.append(
                    searchable_text.split()
                )

        self.bm25 = BM25Okapi(corpus)

    def search(self, query, k=20):

        tokens = query.lower().split()

        scores = self.bm25.get_scores(tokens)

        ranked = sorted(
            zip(self.documents, scores),
            key=lambda x: x[1],
            reverse=True,
        )

        return [
            doc
            for doc, _
            in ranked[:k]
        ]
    
    def save(self, filename):
        with open(filename, "wb") as file:
            pickle.dump(self, file)

    @classmethod
    def load(cls, filename):
        with open(filename, "rb") as file:
            return pickle.load(file)

    
        
    def retrieve(
    self,
    query,
    k=5,
    module=None,
    types=None,
    python_types=None,
    tryton_model=None,
    document_types=None,
):

            """
            Retrieve documents using BM25 with metadata filters.
            Parameters:
            types:
                Filters metadata["type"].
                Examples:
                    "tryton_source"
                    "custom_module"
                    "implementation_story"

                document_types:
                    Filters metadata["document_type"].
                    Examples:
                        "complete_class"
                        "class_summary"
                        "code_chunk"
            """

            query_tokens = query.split()

            scores = self.bm25.get_scores(query_tokens)

            ranked = sorted(
                zip(self.documents, scores),
                key=lambda x: x[1],
                reverse=True
            )

            unique_results = []
            seen = set()

            for doc, score in ranked:
                # Debug code
                if (
                    doc.metadata.get("class_name") == "Sale"
                    and doc.metadata.get("tryton_model") == "sale.sale"
                ):
                    print("=" * 80)
                    print("SALE FOUND IN RANKED RESULTS")
                    print("=" * 80)
                    print("Score:", score)
                    print("Type:", repr(doc.metadata.get("type")))
                    print(
                        "Document Type:",
                        repr(doc.metadata.get("document_type"))
                    )
                    print(
                        "Python Type:",
                        repr(doc.metadata.get("python_type"))
                    )
                    print(
                        "Tryton Model:",
                        repr(doc.metadata.get("tryton_model"))
                    )
                    print("=" * 80)

                # Skip documents with zero score
                if score <= 0:
                    continue

                # Debug code
                if (
                    doc.metadata.get("class_name") == "Sale"
                    and doc.metadata.get("document_type") == "complete_class"
                ):
                    print("=" * 80)
                    print("SALE COMPLETE CLASS BEFORE FILTERS")
                    print("=" * 80)
                    print("Score:", score)
                    print("Module:", repr(doc.metadata.get("module")))
                    print("Requested module:", repr(module))
                    print("Type:", repr(doc.metadata.get("type")))
                    print("Document Type:", repr(doc.metadata.get("document_type")))
                    print("Requested document types:", repr(document_types))
                    print("Python Type:", repr(doc.metadata.get("python_type")))
                    print("Requested python types:", repr(python_types))
                    print("Tryton Model:", repr(doc.metadata.get("tryton_model")))
                    print("Requested Tryton Model:", repr(tryton_model))
                # Filter by module
                if (
                    module is not None
                    and doc.metadata.get("module") != module
                ):
                    continue

                # Filter by document type
                if (
                    types is not None
                    and doc.metadata.get("type") not in types
                ):
                    continue

                if (
                    document_types is not None
                    and doc.metadata.get("document_type")
                    not in document_types
                ):
                    continue

                # Filter by python type
                if (
                    python_types is not None
                    and doc.metadata.get("python_type") not in python_types
                ):
                    continue

                if tryton_model is not None:

                    # Debug code
                    if (
                        doc.metadata.get("class_name") == "Sale"
                        and doc.metadata.get("tryton_model") == "sale.sale"
                    ):
                        print("=" * 80)
                        print("SALE FOUND DURING RETRIEVAL")
                        print("=" * 80)
                        print("Type:", repr(doc.metadata.get("type")))
                        print(
                            "Document Type:",
                            repr(doc.metadata.get("document_type"))
                        )
                        print(
                            "Python Type:",
                            repr(doc.metadata.get("python_type"))
                        )
                        print(
                            "Tryton Model:",
                            repr(doc.metadata.get("tryton_model"))
                        )
                        print("=" * 80)

                    doc_type = doc.metadata.get("type")
                    if doc_type in {
                        "tryton_source",
                        "custom_module",
                    }:
                        if doc.metadata.get("tryton_model") != tryton_model:
                            continue

                    elif doc_type == "implementation_story":
                        pass

                # Remove duplicate chunks
                key = (
                    doc.metadata.get("source"),
                    doc.page_content
                )

                if key in seen:
                    continue

                seen.add(key)

                unique_results.append(
                    (doc, score)
                )

                # Debug code
                if (
                    doc.metadata.get("class_name") == "Sale"
                    and doc.metadata.get("document_type") == "complete_class"
                ):
                    print("=" * 80)
                    print("SALE COMPLETE CLASS ADDED TO RETRIEVAL RESULTS")
                    print("=" * 80)
                    print("Score:", score)
                    print("Class:", doc.metadata.get("class_name"))
                    print("Model:", doc.metadata.get("tryton_model"))
                    print("Document Type:", doc.metadata.get("document_type"))
                    
                if len(unique_results) >= k:
                    break

            return unique_results
    
   
    def retrieve_for_intent(self, intent, k=5):
        """
        Perform two-stage BM25 retrieval.

        Stage 1:
            Find relevant implementation stories and custom modules..

        Stage 2:
            Find the complete Tryton model and relevant source code
            chunks for that model.

        Returns:
            tuple:
                stage1_results
                stage2_results
        
        """

        module = intent.get("module")
        tryton_model = intent.get("model")

        search_terms = intent.get(
            "search_terms",
            []
        )

        new_field = intent.get(
            "new_field",
            ""
        )

        field_type = intent.get(
            "field_type",
            ""
        )
          


        # --------------------------------------------------
        # Stage 1
        # --------------------------------------------------
        stage1_terms = [
            *search_terms,
            module,
            tryton_model,
            new_field,
            field_type,
        ]

        stage1_terms = [
            term
            for term in stage1_terms
            if term
        ]

        stage1_query = " ".join(
            stage1_terms
        )

        
        stage1_results = self.retrieve(
            stage1_query,
            k=k,
            module=module,
            types=[
                "implementation_story",
                "custom_module",
            ],
        )


        # --------------------------------------------------
        # Stage 2A
        # Retrieve complete model class
        # ----------------------------

        stage2a_results = self.retrieve_complete_model(
            tryton_model=tryton_model,
            k=10,
            module=module,
            #document_types=[
            #    "tryton_source",
            #],
            #document_subtypes=[
            #    "complete_class",
            #],

            #python_types=[
            #    "tryton_model_definition",
            #],
            #tryton_model=tryton_model,
        )

        
        # --------------------------------------------------
        # Stage 2B
        # Retrieve source code chunks
        # --------------------------------------------------

        stage2_terms = [
            *search_terms,
            tryton_model,
            new_field,
            field_type,
        ]

        stage2_terms = [
            term
            for term in stage2_terms
            if term
        ]

        stage2_query = " ".join(
            stage2_terms
        )



        stage2_results = self.retrieve(
            stage2_query,
            k=k,
            module=module,
            types=[
                "tryton_source",
            ],
            document_types=[
                "code_chunk",
            ],
            tryton_model=tryton_model,
            python_types=[
                "tryton_model_definition",
            ],
        )


        # --------------------------------------------------
        # Combine Stage 2 results
        # --------------------------------------------------
        combined_stage2 = []

        seen = set()

        for doc, score in (
            stage2a_results
            + stage2_results
        ):

            key = (
                doc.metadata.get("source"),
                doc.metadata.get("document_type"),
                doc.page_content,
            )

            if key in seen:
                continue

            seen.add(key)

            combined_stage2.append(
                (doc, score)
            )
        
               
        return (
            stage1_results,
            combined_stage2[:k],
        )

    def retrieve_complete_model(
        self,
        module,
        tryton_model,
        k=1,
    ):
        """
        Retrieve complete Tryton model definitions
        using metadata filters.
        """
        results = []
        for doc in self.documents:
            if doc.metadata.get("module") != module:
                continue

            if doc.metadata.get("type") != "tryton_source":
                continue

            if (
                doc.metadata.get("tryton_model")
                != tryton_model
            ):
                continue

            if (
                doc.metadata.get("document_type")
                != "complete_class"
            ):
                continue

            if (
                doc.metadata.get("python_type")
                != "tryton_model_definition"
            ):
                continue

            results.append(
            (doc, 0.0)
            )

            if len(results) >= k:
                break
        return results


    def debug_complete_models(self):
        """
        Print metadata for all complete model documents.
        """

        for doc in self.documents:

            if (
                doc.metadata.get("document_type")
                == "complete_class"
            ):
                print("=" * 80)
                print("COMPLETE CLASS FOUND")
                print("Source:", doc.metadata.get("source"))
                print("Type:", doc.metadata.get("type"))
                print("Module:", doc.metadata.get("module"))
                print(
                    "Tryton Model:",
                    doc.metadata.get("tryton_model"),
                )
                print(
                    "Document Type:",
                    doc.metadata.get("document_type"),
                )
                print(
                    "Python Type:",
                    doc.metadata.get("python_type"),
                )
                print(
                    "Class:",
                    doc.metadata.get("class_name"),
                )


    def debug_sale_documents(self):
        """
        Print metadata for documents originating from sale.py.
        """

        count = 0

        for doc in self.documents:

            source = doc.metadata.get("source", "")

            if source.endswith("sale.py"):

                count += 1

                print("=" * 80)
                print("SALE.PY DOCUMENT")
                print("Source:", source)
                print("Type:", doc.metadata.get("type"))
                print("Module:", doc.metadata.get("module"))
                print(
                    "Tryton Model:",
                    doc.metadata.get("tryton_model"),
                )
                print(
                    "Document Type:",
                    doc.metadata.get("document_type"),
                )
                print(
                    "Python Type:",
                    doc.metadata.get("python_type"),
                )
                print(
                    "Class:",
                    doc.metadata.get("class_name"),
                )
                print(
                    "Metadata:",
                    doc.metadata,
                )

        print("=" * 80)
        print(
            "Total sale.py documents:",
            count,
        )