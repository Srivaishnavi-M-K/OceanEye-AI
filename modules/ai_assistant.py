
"""
OceanEye AI - Dual Assistant Module

1. Rule-based offline assistant
2. OpenAI-powered assistant (optional)
"""

import re

from modules.ocean_knowledge_base import find_best_answer


class RuleBasedOceanEyeAssistant:

    def __init__(self):
        self.conversation = []

        self.knowledge = [

            {
                "keywords": ["plastic pollution", "plastic waste", "ocean plastic"],
                "answer": (
                    "Marine plastic pollution occurs when plastic waste "
                    "enters oceans, seas and other aquatic environments. "
                    "It can harm marine animals through ingestion and "
                    "entanglement, and can break down into microplastics. "
                    "Reducing single-use plastics, improving waste "
                    "management and cleaning polluted areas can help."
                )
            },

            {
                "keywords": ["microplastic", "micro plastics"],
                "answer": (
                    "Microplastics are tiny plastic particles, generally "
                    "smaller than 5 millimetres. They can come from the "
                    "breakdown of larger plastic objects or manufactured "
                    "small particles. They have been found in marine "
                    "environments and can be ingested by organisms."
                )
            },

            {
                "keywords": ["marine pollution", "ocean pollution", "sea pollution"],
                "answer": (
                    "Marine pollution is the introduction of harmful "
                    "materials or energy into marine environments. "
                    "Sources include plastic waste, oil spills, untreated "
                    "wastewater, agricultural runoff and industrial "
                    "discharges. Prevention requires responsible waste "
                    "management, monitoring and environmental protection."
                )
            },

            {
                "keywords": ["oil spill", "oil pollution"],
                "answer": (
                    "An oil spill is the release of petroleum into the "
                    "environment, often affecting oceans and coastal "
                    "ecosystems. Oil can coat marine animals, damage "
                    "habitats and affect food webs. Response methods "
                    "include containment, recovery and appropriate "
                    "shoreline cleanup."
                )
            },

            {
                "keywords": ["coral reef", "coral reefs"],
                "answer": (
                    "Coral reefs are diverse marine ecosystems built "
                    "by coral animals. They provide habitat for many "
                    "species, support fisheries and help protect some "
                    "coastlines. They face threats including warming "
                    "oceans, acidification, pollution and destructive "
                    "human activities."
                )
            },

            {
                "keywords": ["marine biodiversity", "ocean biodiversity"],
                "answer": (
                    "Marine biodiversity refers to the variety of life "
                    "in oceans and seas, including animals, plants, "
                    "microorganisms and ecosystems. It supports food "
                    "webs, ecological balance and human livelihoods."
                )
            },

            {
                "keywords": ["endangered marine animals", "endangered sea animals"],
                "answer": (
                    "Threatened marine species include several turtles, "
                    "whales, sharks, rays and other organisms. Their "
                    "threats vary by species and include habitat loss, "
                    "bycatch, pollution, climate change and overfishing. "
                    "Conservation status should be checked using "
                    "authoritative sources such as the IUCN Red List."
                )
            },

            {
                "keywords": ["marine animals", "sea animals", "ocean animals"],
                "answer": (
                    "Marine animals include fish, sharks, rays, whales, "
                    "dolphins, turtles, jellyfish, crabs, molluscs and "
                    "many other organisms. They occupy different roles "
                    "in marine food webs and ecosystems."
                )
            },

            {
                "keywords": ["marine ecosystem", "ocean ecosystem"],
                "answer": (
                    "Marine ecosystems are communities of organisms "
                    "interacting with their physical ocean environment. "
                    "Examples include coral reefs, mangroves, seagrass "
                    "beds, estuaries and the open ocean."
                )
            },

            {
                "keywords": ["ocean acidification"],
                "answer": (
                    "Ocean acidification occurs when seawater absorbs "
                    "carbon dioxide from the atmosphere, changing its "
                    "chemistry and lowering its pH. It can make it harder "
                    "for some organisms, such as corals and shell-forming "
                    "animals, to build and maintain calcium carbonate "
                    "structures."
                )
            },

            {
                "keywords": ["global warming", "climate change", "ocean warming"],
                "answer": (
                    "Climate change affects oceans through warming, "
                    "sea-level rise, changing currents, deoxygenation "
                    "and acidification. These changes can affect marine "
                    "habitats, species distributions and fisheries."
                )
            },

            {
                "keywords": ["marine conservation", "ocean conservation"],
                "answer": (
                    "Marine conservation protects ocean species, "
                    "habitats and ecological processes. Important actions "
                    "include reducing pollution, protecting marine "
                    "habitats, sustainable fishing, scientific monitoring "
                    "and establishing effectively managed marine "
                    "protected areas."
                )
            },

            {
                "keywords": ["reduce plastic", "avoid plastic", "plastic alternatives"],
                "answer": (
                    "You can help reduce plastic pollution by carrying "
                    "reusable bags and bottles, avoiding unnecessary "
                    "single-use packaging, sorting waste correctly, "
                    "recycling where suitable facilities exist and "
                    "participating in responsible cleanup activities."
                )
            },

            {
                "keywords": ["what is yolo", "explain yolo", "yolo model"],
                "answer": (
                    "YOLO stands for You Only Look Once. It is a family "
                    "of computer vision models designed for object "
                    "detection. It predicts object classes and bounding "
                    "boxes in images or video frames. OceanEye AI uses "
                    "a YOLO-based FathomNet model."
                )
            },

            {
                "keywords": ["confidence score", "detection confidence"],
                "answer": (
                    "A detection confidence score is the model's "
                    "confidence associated with a predicted object "
                    "class and box. For example, 80% means the model "
                    "assigned that prediction a confidence of 0.80. "
                    "It does not mean the prediction is 80% scientifically "
                    "accurate or guaranteed to be correct."
                )
            },

            {
                "keywords": ["false positive", "wrong detection", "incorrect detection"],
                "answer": (
                    "A false positive occurs when a detection system "
                    "identifies an object that is not actually present. "
                    "Computer vision models can confuse visually similar "
                    "patterns. Better training data, evaluation, "
                    "threshold tuning and careful validation can help "
                    "reduce false positives."
                )
            },

            {
                "keywords": ["bytetrack", "object tracking", "tracking objects"],
                "answer": (
                    "ByteTrack is an object tracking method that "
                    "associates detections across video frames to "
                    "estimate object identities over time. Tracking "
                    "IDs are estimates and can be lost or reassigned, "
                    "so they should not be treated as perfect object counts."
                )
            },

            {
                "keywords": ["what is oceaneye", "about oceaneye", "oceaneye ai"],
                "answer": (
                    "OceanEye AI is an AI-powered marine trash detection "
                    "project. It uses a YOLO-based FathomNet model to "
                    "analyse uploaded images and videos, identify "
                    "predicted object categories and provide detection "
                    "statistics. Its outputs are experimental model "
                    "predictions, not scientifically verified pollution "
                    "measurements."
                )
            },

            {
                "keywords": ["fathomnet", "model source"],
                "answer": (
                    "FathomNet is an initiative and platform supporting "
                    "the collection and use of underwater imagery and "
                    "annotations for marine science. OceanEye AI uses "
                    "the FathomNet Trash Detector model. Refer to the "
                    "original model documentation for its provenance "
                    "and licensing details."
                )
            },

            {
                "keywords": ["artificial intelligence", "what is ai"],
                "answer": (
                    "Artificial intelligence is a field of computing "
                    "that develops systems capable of performing tasks "
                    "such as recognising patterns, understanding language "
                    "and making predictions. Machine learning is one "
                    "approach within AI."
                )
            },

            {
                "keywords": ["machine learning", "what is ml"],
                "answer": (
                    "Machine learning is a branch of AI in which computer "
                    "systems learn patterns from data to make predictions "
                    "or decisions. Its performance depends on the "
                    "training data, model design and evaluation."
                )
            },

            {
                "keywords": ["deep learning", "neural network"],
                "answer": (
                    "Deep learning is a type of machine learning based "
                    "on neural networks with multiple layers. It is "
                    "widely used in image recognition, speech processing "
                    "and natural language applications."
                )
            },

            {
                "keywords": ["what is python", "python programming"],
                "answer": (
                    "Python is a general-purpose programming language "
                    "known for readable syntax and a large ecosystem "
                    "of libraries. It is commonly used in AI, data "
                    "analysis, automation, web development and scientific "
                    "computing."
                )
            },

            {
                "keywords": ["what is streamlit", "streamlit"],
                "answer": (
                    "Streamlit is a Python framework for building "
                    "interactive data applications and dashboards. "
                    "OceanEye AI uses Streamlit to provide its user "
                    "interface."
                )
            },

            {
                "keywords": ["what is a computer", "computer definition"],
                "answer": (
                    "A computer is an electronic device that accepts "
                    "input, processes and stores data, and produces "
                    "output according to instructions."
                )
            },

            {
                "keywords": ["thank you", "thanks"],
                "answer": (
                    "You're very welcome! I'm happy to help you learn "
                    "about oceans, marine conservation and technology."
                )
            },

            {
                "keywords": ["hello", "hi", "hey"],
                "answer": (
                    "Hello! Welcome to OceanEye AI. You can ask me about "
                    "marine pollution, ocean ecosystems, marine animals, "
                    "AI detection technology and more. What would you "
                    "like to explore?"
                )
            },

            {
                "keywords": ["who are you", "your name"],
                "answer": (
                    "I'm the OceanEye Offline Assistant. I provide "
                    "built-in educational information about marine "
                    "environments, OceanEye AI and selected general "
                    "knowledge topics."
                )
            },

            {
                "keywords": ["what can you do", "your capabilities", "help me"],
                "answer": (
                    "I can answer supported questions about marine "
                    "pollution, plastic waste, ocean ecosystems, "
                    "conservation, marine animals, YOLO, object tracking, "
                    "confidence scores, OceanEye AI and selected "
                    "general knowledge topics. I work offline using "
                    "built-in knowledge."
                )
            }
        ]


        self.knowledge.extend([
            {
                "keywords": ["precision", "what is precision"],
                "answer": (
                    "Precision measures how many predicted positive "
                    "detections were actually positive. It is calculated "
                    "as TP / (TP + FP). Higher precision means fewer "
                    "false positives."
                )
            },
            {
                "keywords": ["recall", "what is recall"],
                "answer": (
                    "Recall measures how many actual positive cases "
                    "were correctly identified. It is calculated as "
                    "TP / (TP + FN). Higher recall means fewer "
                    "false negatives."
                )
            },
            {
                "keywords": ["f1 score", "f1"],
                "answer": (
                    "The F1-score is the harmonic mean of precision "
                    "and recall. It balances false-positive and "
                    "false-negative concerns. It ranges from 0 to 1."
                )
            },
            {
                "keywords": ["confusion matrix", "true positive", "false negative"],
                "answer": (
                    "A confusion matrix summarizes predictions using "
                    "four values: true positives (TP), true negatives "
                    "(TN), false positives (FP) and false negatives "
                    "(FN). It helps evaluate a model against labelled "
                    "ground-truth data."
                )
            },
            {
                "keywords": ["mean average precision", "what is map", "map metric"],
                "answer": (
                    "Mean Average Precision (mAP) is an object detection "
                    "evaluation metric based on precision-recall "
                    "performance across classes and specified IoU "
                    "thresholds. It requires suitable labelled "
                    "ground-truth bounding boxes. OceanEye AI does "
                    "not calculate mAP from simple trash/non-trash "
                    "labels alone."
                )
            },
            {
                "keywords": ["scientific evaluation", "evaluate the model"],
                "answer": (
                    "Scientific model evaluation compares predictions "
                    "with independently labelled ground truth. "
                    "Metrics such as precision, recall and F1-score "
                    "can assess classification performance. Object "
                    "detection metrics such as mAP require bounding-box "
                    "annotations and appropriate IoU evaluation."
                )
            }
        ])


    def ask(self, question, analysis_context=None):

        if not question or not question.strip():
            return "Please enter a question."

        text = question.lower().strip()
        normalized = re.sub(r"[^a-z0-9\\s]", " ", text)
        normalized = " ".join(normalized.split())

        # Build a factual summary from supplied analysis results.
        context_parts = []

        if isinstance(analysis_context, dict):

            image = analysis_context.get("image")

            if isinstance(image, dict):
                context_parts.append(
                    "Image analysis: "
                    f"{image.get('trash_detections', 0)} predicted "
                    "trash detections, "
                    f"{image.get('other_detections', 0)} other "
                    "detections, and "
                    f"{image.get('total_detections', 0)} total "
                    "detections."
                )

                screening = image.get("pollution_screening")

                if screening:
                    context_parts.append(
                        f"Image screening indicator: {screening}."
                    )

                class_counts = image.get("class_counts", {})

                if isinstance(class_counts, dict) and class_counts:
                    context_parts.append(
                        f"Image class breakdown: {class_counts}."
                    )

            video = analysis_context.get("video")

            if isinstance(video, dict):
                context_parts.append(
                    "Video analysis: "
                    f"{video.get('frames_processed', 0)} frames "
                    "processed, "
                    f"{video.get('trash_detections', 0)} frame-level "
                    "trash detections, and "
                    f"{video.get('estimated_unique_trash', 0)} "
                    "estimated unique trash objects."
                )

                context_parts.append(
                    f"Total video detections: "
                    f"{video.get('total_detections', 0)}."
                )

                context_parts.append(
                    "Video frame detections and estimated unique "
                    "objects are different quantities. Tracking "
                    "estimates may contain errors."
                )

                class_counts = video.get("class_counts", {})

                if isinstance(class_counts, dict) and class_counts:
                    context_parts.append(
                        f"Video class breakdown: {class_counts}."
                    )

        context_summary = "\n".join(context_parts)

        # Detect questions asking about actual analysis results.
        analysis_question = any(
            term in normalized
            for term in [
                "my image", "image analysis", "my video",
                "video analysis", "my analysis", "analysis result",
                "what did it detect", "how much trash",
                "how many trash", "detection result",
                "what does my video", "what does my image"
            ]
        )

        if context_summary and analysis_question:
            answer = (
                "Here is the information from your selected "
                "OceanEye AI analysis:\n\n"
                + context_summary
                + "\n\nThese are model predictions, not "
                "scientifically verified environmental measurements."
            )

        else:
            if normalized in [
                "good morning", "good afternoon", "good evening"
            ]:
                answer = (
                    "Hello! Welcome to OceanEye AI. "
                    "How can I help you today?"
                )
            else:
                # First search the expanded 200-question knowledge base.
                # It supports paraphrases and common terminology variants.
                knowledge_match = find_best_answer(question)

                if knowledge_match:
                    answer = knowledge_match["answer"]
                else:
                    # Preserve the original built-in rules as a fallback.
                    best_match = None
                    best_score = 0

                    for item in self.knowledge:
                        for keyword in item["keywords"]:

                            keyword = keyword.lower()

                            if keyword in normalized:
                                score = (
                                    len(keyword.split()) * 10
                                    + len(keyword)
                                )

                                if score > best_score:
                                    best_score = score
                                    best_match = item["answer"]

                    if best_match:
                        answer = best_match
                    else:
                        answer = (
                            "I'm sorry, I don't have a reliable built-in "
                            "answer for that question yet. I work using a "
                            "curated offline knowledge base, so my coverage "
                            "is limited. Try rephrasing the question or "
                            "searching the OceanEye question bank."
                        )

            if context_summary:
                answer += (
                    "\n\nYour selected analysis context is available:\n"
                    + context_summary
                    + "\nThese values are model predictions and "
                    "should not be treated as scientifically verified "
                    "measurements."
                )

        self.conversation.append({
            "question": question,
            "answer": answer
        })

        return answer

    def reset_conversation(self):
        self.conversation.clear()


class OceanEyeAssistant:

    """Optional OpenAI-powered assistant."""

    def __init__(self, api_key, model="gpt-4.1-mini"):

        if not api_key:
            raise ValueError("OpenAI API key is required.")

        from openai import OpenAI

        self.client = OpenAI(api_key=api_key)
        self.model = model

        self.system_prompt = """
        You are OceanEye AI Assistant.

        Answer questions about marine science, pollution,
        conservation, computer vision, OceanEye AI and general
        knowledge.

        Be clear, accurate and beginner-friendly.

        Never invent detection results, pollution measurements
        or scientific performance metrics.

        Distinguish model predictions from verified facts.
        Be transparent about uncertainty.
        """

        self.conversation = [
            {"role": "system", "content": self.system_prompt}
        ]

    def ask(self, question, analysis_context=None):

        if not question or not question.strip():
            raise ValueError("Please enter a question.")

        user_message = question.strip()

        if analysis_context:
            user_message += (
                "\n\nAnalysis context:\n" + str(analysis_context)
            )

        messages = self.conversation + [
            {"role": "user", "content": user_message}
        ]

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.5
        )

        answer = response.choices[0].message.content

        self.conversation.append({
            "role": "user",
            "content": user_message
        })

        self.conversation.append({
            "role": "assistant",
            "content": answer
        })

        return answer

    def reset_conversation(self):
        self.conversation = [
            {"role": "system", "content": self.system_prompt}
        ]


print("OceanEye AI dual assistant module loaded.")
