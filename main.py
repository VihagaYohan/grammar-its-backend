# ========================================
# FILE: main.py - Complete Backend with Hint Class Support
# ========================================
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict
from enum import Enum
from datetime import datetime
from owlready2 import get_ontology, Thing, ObjectProperty, DataProperty

app = FastAPI(
    title="English Grammar ITS API",
    description="Intelligent Tutoring System for English Grammar with Ontology",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========================================
# ONTOLOGY SETUP
# ========================================

# onto = get_ontology("http://www.semanticweb.org/grammarits/ontologies/2024/english-grammar")
ONT_PATH = "english-grammar.owl"
onto = get_ontology(ONT_PATH).load()

with onto:
    class GrammarConcept(Thing):
        pass
    
    class PartOfSpeech(GrammarConcept):
        pass
    
    class Noun(PartOfSpeech):
        pass
    
    class Verb(PartOfSpeech):
        pass
    
    class Adjective(PartOfSpeech):
        pass
    
    class Adverb(PartOfSpeech):
        pass
    
    class Pronoun(PartOfSpeech):
        pass
    
    class Preposition(PartOfSpeech):
        pass
    
    class Conjunction(PartOfSpeech):
        pass
    
    class SentenceComponent(GrammarConcept):
        pass
    
    class Subject(SentenceComponent):
        pass
    
    class Predicate(SentenceComponent):
        pass
    
    class Object(SentenceComponent):
        pass
    
    class SentenceType(GrammarConcept):
        pass
    
    class SimpleSentence(SentenceType):
        pass
    
    class CompoundSentence(SentenceType):
        pass
    
    class ComplexSentence(SentenceType):
        pass
    
    class Exercise(Thing):
        pass
    
    class IdentificationExercise(Exercise):
        pass
    
    class ConstructionExercise(Exercise):
        pass
    
    class CorrectionExercise(Exercise):
        pass
    
    class DifficultyLevel(Thing):
        pass
    
    class Beginner(DifficultyLevel):
        pass
    
    class Intermediate(DifficultyLevel):
        pass
    
    class Advanced(DifficultyLevel):
        pass
    
    class Hint(Thing):
        pass
    
    # Object Properties
    class hasComponent(ObjectProperty):
        domain = [SentenceType]
        range = [SentenceComponent]
    
    class hasDifficulty(ObjectProperty):
        domain = [Exercise]
        range = [DifficultyLevel]
    
    class testsKnowledge(ObjectProperty):
        domain = [Exercise]
        range = [GrammarConcept]
    
    class requiresKnowledge(ObjectProperty):
        domain = [GrammarConcept]
        range = [GrammarConcept]
    
    class hasPrerequisite(ObjectProperty):
        domain = [Exercise]
        range = [Exercise]
    
    class hasHint(ObjectProperty):
        domain = [Exercise]
        range = [Hint]
    
    # Data Properties
    class hasDefinition(DataProperty):
        domain = [GrammarConcept]
        range = [str]
    
    class hasExample(DataProperty):
        domain = [GrammarConcept]
        range = [str]
    
    class hasRule(DataProperty):
        domain = [GrammarConcept]
        range = [str]
    
    class exerciseQuestion(DataProperty):
        domain = [Exercise]
        range = [str]
    
    class correctAnswer(DataProperty):
        domain = [Exercise]
        range = [str]
    
    class exerciseExplanation(DataProperty):
        domain = [Exercise]
        range = [str]
    
    class hasPoints(DataProperty):
        domain = [Exercise]
        range = [int]
    
    class hintText(DataProperty):
        domain = [Hint]
        range = [str]
    
    class hintLevel(DataProperty):
        domain = [Hint]
        range = [int]
    
    class hintOrder(DataProperty):
        domain = [Hint]
        range = [int]

# ========================================
# PYDANTIC MODELS
# ========================================

class DifficultyLevelEnum(str, Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"

class ExerciseTypeEnum(str, Enum):
    identification = "identification"
    construction = "construction"
    correction = "correction"

class ConceptResponse(BaseModel):
    concept_id: str
    name: str
    category: str
    definition: str
    examples: List[str]
    rules: List[str]
    difficulty: DifficultyLevelEnum

class ExerciseResponse(BaseModel):
    id: str
    question: str
    correct_answer: str
    explanation: str
    hints: List[str]
    points: int
    difficulty: DifficultyLevelEnum
    exercise_type: ExerciseTypeEnum
    concept_id: str

class UserAnswerRequest(BaseModel):
    exercise_id: str
    user_answer: str = Field(..., min_length=1)
    hint_used: int = 0
    
    @validator('user_answer')
    def answer_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Answer cannot be empty')
        return v.strip()

class ValidationResponse(BaseModel):
    is_correct: bool
    feedback: str
    points_earned: int
    correct_answer: str
    explanation: str
    similarity_score: float
    detailed_feedback: List[str]
    encouragement: str

class HintRequest(BaseModel):
    exercise_id: str
    hint_level: int = Field(default=1, ge=1, le=3)

class HintResponse(BaseModel):
    hint: str
    hint_level: int
    remaining_hints: int
    points_penalty: int

class ProgressResponse(BaseModel):
    student_id: str
    total_exercises: int
    completed_exercises: int
    total_points: int
    earned_points: int
    accuracy: float
    current_level: DifficultyLevelEnum
    streak: int
    achievements: List[str]

# ========================================
# IN-MEMORY DATABASE
# ========================================

exercises_db: Dict[str, Dict] = {}
concepts_db: Dict[str, Dict] = {}
progress_db: Dict[str, Dict] = {}
hint_usage_db: Dict[str, Dict] = {}

# ========================================
# ONTOLOGY HELPER FUNCTIONS
# ========================================

def initialize_ontology_data():
    """Initialize ontology with grammar concepts, exercises, and hints"""
    
    with onto:
        # Create Difficulty Levels
        beginner_level = Beginner("beginner_level")
        intermediate_level = Intermediate("intermediate_level")
        advanced_level = Advanced("advanced_level")
        
        # Create Grammar Concepts
        noun_concept = Noun("noun_concept")
        noun_concept.hasDefinition = ["A word that represents a person, place, thing, or idea"]
        noun_concept.hasExample = ["cat", "London", "happiness", "teacher", "book"]
        noun_concept.hasRule = [
            "Nouns can be singular or plural",
            "Proper nouns are capitalized",
            "Nouns can function as subjects or objects",
            "Common nouns are not capitalized unless starting a sentence"
        ]
        
        verb_concept = Verb("verb_concept")
        verb_concept.hasDefinition = ["A word that expresses an action, occurrence, or state of being"]
        verb_concept.hasExample = ["run", "is", "think", "become", "write"]
        verb_concept.hasRule = [
            "Verbs must agree with their subjects in number",
            "Verbs change form based on tense",
            "Every complete sentence needs a verb",
            "Action verbs show what the subject does"
        ]
        
        adjective_concept = Adjective("adjective_concept")
        adjective_concept.hasDefinition = ["A word that describes or modifies a noun"]
        adjective_concept.hasExample = ["beautiful", "quick", "tall", "happy", "red"]
        adjective_concept.hasRule = [
            "Adjectives usually come before the noun they modify",
            "Adjectives can also come after linking verbs",
            "Adjectives answer 'what kind', 'which one', or 'how many'",
            "Multiple adjectives follow a specific order"
        ]
        
        subject_concept = Subject("subject_concept")
        subject_concept.hasDefinition = ["The person or thing performing the action in a sentence"]
        subject_concept.hasExample = ["The cat sleeps", "She runs", "Dogs bark"]
        subject_concept.hasRule = [
            "Subject usually comes before the verb",
            "Subject determines verb conjugation",
            "Every sentence must have a subject",
            "The subject answers 'who' or 'what' before the verb"
        ]
        
        # Create Hints for Exercise 1
        hint1_ex1 = Hint("hint1_ex1")
        hint1_ex1.hintText = ["Nouns are naming words - they name people, places, or things"]
        hint1_ex1.hintLevel = [1]
        hint1_ex1.hintOrder = [1]
        
        hint2_ex1 = Hint("hint2_ex1")
        hint2_ex1.hintText = ["Look for words that answer 'what' in the sentence"]
        hint2_ex1.hintLevel = [2]
        hint2_ex1.hintOrder = [2]
        
        hint3_ex1 = Hint("hint3_ex1")
        hint3_ex1.hintText = ["There are two concrete objects mentioned in this sentence"]
        hint3_ex1.hintLevel = [3]
        hint3_ex1.hintOrder = [3]
        
        # Create Exercise 1
        ex1 = IdentificationExercise("exercise_1")
        ex1.exerciseQuestion = ["Identify all the nouns in this sentence: The cat sleeps on the soft mat."]
        ex1.correctAnswer = ["cat, mat"]
        ex1.exerciseExplanation = ["'Cat' and 'mat' are nouns because they name things. 'The' is an article, 'sleeps' is a verb, 'on' is a preposition, and 'soft' is an adjective."]
        ex1.hasPoints = [10]
        ex1.hasDifficulty = [beginner_level]
        ex1.testsKnowledge = [noun_concept]
        ex1.hasHint = [hint1_ex1, hint2_ex1, hint3_ex1]
        
        # Create Hints for Exercise 2
        hint1_ex2 = Hint("hint1_ex2")
        hint1_ex2.hintText = ["The subject is the person or thing doing the action"]
        hint1_ex2.hintLevel = [1]
        hint1_ex2.hintOrder = [1]
        
        hint2_ex2 = Hint("hint2_ex2")
        hint2_ex2.hintText = ["Ask yourself: Who is running?"]
        hint2_ex2.hintLevel = [2]
        hint2_ex2.hintOrder = [2]
        
        hint3_ex2 = Hint("hint3_ex2")
        hint3_ex2.hintText = ["It is a pronoun at the beginning of the sentence"]
        hint3_ex2.hintLevel = [3]
        hint3_ex2.hintOrder = [3]
        
        # Create Exercise 2
        ex2 = IdentificationExercise("exercise_2")
        ex2.exerciseQuestion = ["What is the subject in this sentence: She runs quickly through the park."]
        ex2.correctAnswer = ["She"]
        ex2.exerciseExplanation = ["'She' is the subject because it is the person performing the action (runs). The subject tells us who or what the sentence is about."]
        ex2.hasPoints = [10]
        ex2.hasDifficulty = [beginner_level]
        ex2.testsKnowledge = [subject_concept]
        ex2.hasHint = [hint1_ex2, hint2_ex2, hint3_ex2]
        
        # Create Hints for Exercise 3
        hint1_ex3 = Hint("hint1_ex3")
        hint1_ex3.hintText = ["Start with a capital letter and end with a period"]
        hint1_ex3.hintLevel = [1]
        hint1_ex3.hintOrder = [1]
        
        hint2_ex3 = Hint("hint2_ex3")
        hint2_ex3.hintText = ["The subject should come first, then the verb"]
        hint2_ex3.hintLevel = [2]
        hint2_ex3.hintOrder = [2]
        
        hint3_ex3 = Hint("hint3_ex3")
        hint3_ex3.hintText = ["You may need to add an article like 'the' or 'a'"]
        hint3_ex3.hintLevel = [3]
        hint3_ex3.hintOrder = [3]
        
        # Create Exercise 3
        ex3 = ConstructionExercise("exercise_3")
        ex3.exerciseQuestion = ["Construct a simple sentence using these words: dog, barks, loudly"]
        ex3.correctAnswer = ["The dog barks loudly."]
        ex3.exerciseExplanation = ["A simple sentence needs a subject (dog), a verb (barks), and proper capitalization and punctuation. 'Loudly' is an adverb describing how the dog barks."]
        ex3.hasPoints = [15]
        ex3.hasDifficulty = [intermediate_level]
        ex3.testsKnowledge = [verb_concept]
        ex3.hasHint = [hint1_ex3, hint2_ex3, hint3_ex3]
        
        # Create Hints for Exercise 4
        hint1_ex4 = Hint("hint1_ex4")
        hint1_ex4.hintText = ["Check capitalization at the beginning"]
        hint1_ex4.hintLevel = [1]
        hint1_ex4.hintOrder = [1]
        
        hint2_ex4 = Hint("hint2_ex4")
        hint2_ex4.hintText = ["The verb tense should match 'yesterday' (past tense)"]
        hint2_ex4.hintLevel = [2]
        hint2_ex4.hintOrder = [2]
        
        hint3_ex4 = Hint("hint3_ex4")
        hint3_ex4.hintText = ["Don't forget the period at the end"]
        hint3_ex4.hintLevel = [3]
        hint3_ex4.hintOrder = [3]
        
        # Create Exercise 4
        ex4 = CorrectionExercise("exercise_4")
        ex4.exerciseQuestion = ["Correct this sentence: the teacher explain the lesson yesterday"]
        ex4.correctAnswer = ["The teacher explained the lesson yesterday."]
        ex4.exerciseExplanation = ["Corrections needed: (1) Capitalize 'The' at the start, (2) Change 'explain' to past tense 'explained' to match 'yesterday', (3) Add a period at the end."]
        ex4.hasPoints = [20]
        ex4.hasDifficulty = [intermediate_level]
        ex4.testsKnowledge = [verb_concept]
        ex4.hasHint = [hint1_ex4, hint2_ex4, hint3_ex4]
        
        # Create Hints for Exercise 5
        hint1_ex5 = Hint("hint1_ex5")
        hint1_ex5.hintText = ["Adjectives describe nouns - they tell us what something is like"]
        hint1_ex5.hintLevel = [1]
        hint1_ex5.hintOrder = [1]
        
        hint2_ex5 = Hint("hint2_ex5")
        hint2_ex5.hintText = ["Look for words that describe 'girl' and 'dress'"]
        hint2_ex5.hintLevel = [2]
        hint2_ex5.hintOrder = [2]
        
        hint3_ex5 = Hint("hint3_ex5")
        hint3_ex5.hintText = ["There are three descriptive words in total"]
        hint3_ex5.hintLevel = [3]
        hint3_ex5.hintOrder = [3]
        
        # Create Exercise 5
        ex5 = IdentificationExercise("exercise_5")
        ex5.exerciseQuestion = ["Identify all the adjectives in: The beautiful, tall girl wore a red dress."]
        ex5.correctAnswer = ["beautiful, tall, red"]
        ex5.exerciseExplanation = ["'Beautiful' and 'tall' describe the girl, while 'red' describes the dress. All three words tell us more about the nouns they modify."]
        ex5.hasPoints = [15]
        ex5.hasDifficulty = [intermediate_level]
        ex5.testsKnowledge = [adjective_concept]
        ex5.hasHint = [hint1_ex5, hint2_ex5, hint3_ex5]
        
        # Create Hints for Exercise 6
        hint1_ex6 = Hint("hint1_ex6")
        hint1_ex6.hintText = ["Structure: Subject + Verb + Object"]
        hint1_ex6.hintLevel = [1]
        hint1_ex6.hintOrder = [1]
        
        hint2_ex6 = Hint("hint2_ex6")
        hint2_ex6.hintText = ["Consider adding articles (a, an, the)"]
        hint2_ex6.hintLevel = [2]
        hint2_ex6.hintOrder = [2]
        
        hint3_ex6 = Hint("hint3_ex6")
        hint3_ex6.hintText = ["Remember capitalization and punctuation"]
        hint3_ex6.hintLevel = [3]
        hint3_ex6.hintOrder = [3]
        
        # Create Exercise 6
        ex6 = ConstructionExercise("exercise_6")
        ex6.exerciseQuestion = ["Create a sentence with a subject, verb, and object using these words: student, reads, book"]
        ex6.correctAnswer = ["The student reads the book."]
        ex6.exerciseExplanation = ["Subject: 'student' (who), Verb: 'reads' (action), Object: 'book' (what). Articles 'the' make the sentence more natural."]
        ex6.hasPoints = [20]
        ex6.hasDifficulty = [advanced_level]
        ex6.testsKnowledge = [subject_concept]
        ex6.hasHint = [hint1_ex6, hint2_ex6, hint3_ex6]

def load_concepts_from_ontology():
    """Load concepts from ontology into memory"""
    concepts = {}
    
    concept_mappings = [
        ("noun_concept", "Noun", "parts_of_speech"),
        ("verb_concept", "Verb", "parts_of_speech"),
        ("subject_concept", "Subject", "sentence_components"),
        ("adjective_concept", "Adjective", "parts_of_speech")
    ]
    
    with onto:
        for concept_id, name, category in concept_mappings:
            try:
                concept_instance = onto.search_one(iri=f"*{concept_id}")
                if concept_instance:
                    concepts[concept_id] = {
                        "concept_id": concept_id,
                        "name": name,
                        "category": category,
                        "definition": concept_instance.hasDefinition[0] if concept_instance.hasDefinition else "",
                        "examples": list(concept_instance.hasExample) if concept_instance.hasExample else [],
                        "rules": list(concept_instance.hasRule) if concept_instance.hasRule else [],
                        "difficulty": "beginner"
                    }
            except Exception as e:
                print(f"Error loading concept {concept_id}: {e}")
    
    return concepts

def load_exercises_from_ontology():
    """Load exercises from ontology with Hint objects"""
    exercises = {}
    
    with onto:
        for exercise in onto.Exercise.instances():
            try:
                exercise_id = exercise.name
                
                # Get difficulty
                difficulty_instance = exercise.hasDifficulty[0] if exercise.hasDifficulty else None
                difficulty = "beginner"
                if difficulty_instance:
                    if isinstance(difficulty_instance, onto.Advanced):
                        difficulty = "advanced"
                    elif isinstance(difficulty_instance, onto.Intermediate):
                        difficulty = "intermediate"
                
                # Get exercise type
                exercise_type = "identification"
                if isinstance(exercise, onto.ConstructionExercise):
                    exercise_type = "construction"
                elif isinstance(exercise, onto.CorrectionExercise):
                    exercise_type = "correction"
                
                # Get concept being tested
                concept_id = "noun_concept"
                if exercise.testsKnowledge:
                    knowledge = exercise.testsKnowledge[0]
                    if isinstance(knowledge, onto.Verb):
                        concept_id = "verb_concept"
                    elif isinstance(knowledge, onto.Subject):
                        concept_id = "subject_concept"
                    elif isinstance(knowledge, onto.Adjective):
                        concept_id = "adjective_concept"
                
                # Get hints from Hint objects (NEW!)
                hints = []
                if exercise.hasHint:
                    # Sort hints by hintOrder
                    hint_objects = sorted(
                        exercise.hasHint,
                        key=lambda h: h.hintOrder[0] if h.hintOrder else 0
                    )
                    # Extract hint text
                    hints = [h.hintText[0] for h in hint_objects if h.hintText]
                
                # Store exercise
                exercises[exercise_id] = {
                    "id": exercise_id,
                    "question": exercise.exerciseQuestion[0] if exercise.exerciseQuestion else "",
                    "correct_answer": exercise.correctAnswer[0] if exercise.correctAnswer else "",
                    "explanation": exercise.exerciseExplanation[0] if exercise.exerciseExplanation else "",
                    "hints": hints,  # Now loaded from Hint objects!
                    "points": exercise.hasPoints[0] if exercise.hasPoints else 10,
                    "difficulty": difficulty,
                    "exercise_type": exercise_type,
                    "concept_id": concept_id
                }
            except Exception as e:
                print(f"Error loading exercise {exercise.name}: {e}")
    
    return exercises

# ========================================
# VALIDATION HELPERS
# ========================================

def calculate_similarity(answer1: str, answer2: str) -> float:
    """Calculate Jaccard similarity"""
    import string
    
    answer1 = answer1.lower().strip()
    answer2 = answer2.lower().strip()
    
    if answer1 == answer2:
        return 1.0
    
    translator = str.maketrans('', '', string.punctuation)
    a1_clean = answer1.translate(translator)
    a2_clean = answer2.translate(translator)
    
    if a1_clean == a2_clean:
        return 0.95
    
    words1 = set(a1_clean.split())
    words2 = set(a2_clean.split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = words1.intersection(words2)
    union = words1.union(words2)
    
    return len(intersection) / len(union)

def generate_detailed_feedback(user_answer: str, correct_answer: str, similarity: float) -> List[str]:
    """Generate detailed feedback"""
    feedback = []
    
    user_words = set(user_answer.lower().split())
    correct_words = set(correct_answer.lower().split())
    
    missing_words = correct_words - user_words
    extra_words = user_words - correct_words
    
    if similarity == 1.0:
        feedback.append("✓ Perfect match! Your answer is exactly correct.")
    elif similarity >= 0.9:
        feedback.append("✓ Excellent! Your answer is essentially correct.")
    elif similarity >= 0.7:
        feedback.append("⚠ Good attempt, but there are some differences.")
    else:
        feedback.append("✗ Your answer needs significant revision.")
    
    if missing_words:
        feedback.append(f"Missing: {', '.join(list(missing_words)[:3])}")
    
    if extra_words:
        feedback.append(f"Extra/Incorrect: {', '.join(list(extra_words)[:3])}")
    
    if user_answer and not user_answer[0].isupper() and correct_answer[0].isupper():
        feedback.append("⚠ Remember to start with a capital letter")
    
    if user_answer and not user_answer.rstrip().endswith(('.', '!', '?')) and correct_answer.endswith(('.', '!', '?')):
        feedback.append("⚠ Don't forget the punctuation at the end")
    
    return feedback

def get_encouragement(is_correct: bool, similarity: float, streak: int) -> str:
    """Generate encouraging message"""
    if is_correct:
        messages = [
            "🎉 Excellent work! Keep it up!",
            "⭐ Great job! You're mastering this!",
            "🏆 Perfect! You're on fire!",
            "✨ Outstanding! Keep up the great work!",
            "🎯 Spot on! You've got this!"
        ]
        if streak >= 3:
            return f"🔥 Amazing! {streak} correct in a row! You're unstoppable!"
        return messages[streak % len(messages)]
    elif similarity >= 0.6:
        return "💪 Good effort! Review the feedback and try similar exercises."
    else:
        return "📚 Keep practicing! Review the concept and try again. You've got this!"

def initialize_student_progress(student_id: str):
    """Initialize progress for new student"""
    progress_db[student_id] = {
        "student_id": student_id,
        "total_exercises": len(exercises_db),
        "completed_exercises": 0,
        "total_points": sum(ex["points"] for ex in exercises_db.values()),
        "earned_points": 0,
        "accuracy": 0.0,
        "current_level": "beginner",
        "streak": 0,
        "achievements": [],
        "last_activity": datetime.now().isoformat()
    }
    hint_usage_db[student_id] = {}

# ========================================
# API ENDPOINTS
# ========================================

@app.on_event("startup")
async def startup_event():
    """Initialize ontology and load data"""
    global exercises_db, concepts_db
    
    print("Initializing ontology...")
    initialize_ontology_data()
    
    print("Loading concepts from ontology...")
    concepts_db = load_concepts_from_ontology()
    
    print("Loading exercises from ontology...")
    exercises_db = load_exercises_from_ontology()
    
    print(f"Loaded {len(concepts_db)} concepts and {len(exercises_db)} exercises")

@app.get("/")
async def root():
    return {
        "message": "English Grammar ITS API with Ontology",
        "version": "1.0.0",
        "status": "active",
        "ontology": "OWL-based grammar knowledge with Hint class"
    }

@app.get("/api/concepts", response_model=List[ConceptResponse])
async def get_concepts():
    """Get all grammar concepts from ontology"""
    return list(concepts_db.values())

@app.get("/api/exercises", response_model=List[ExerciseResponse])
async def get_all_exercises():
    """Get all exercises"""
    return list(exercises_db.values())

@app.get("/api/exercises/difficulty/{difficulty}", response_model=List[ExerciseResponse])
async def get_exercises_by_difficulty(difficulty: DifficultyLevelEnum):
    """Get exercises by difficulty"""
    return [ex for ex in exercises_db.values() if ex["difficulty"] == difficulty.value]

@app.post("/api/hint", response_model=HintResponse)
async def get_hint(request: HintRequest, student_id: str = "default"):
    """Get progressive hints for an exercise"""
    if request.exercise_id not in exercises_db:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    exercise = exercises_db[request.exercise_id]
    hints = exercise["hints"]
    
    if not hints:
        raise HTTPException(status_code=404, detail="No hints available")
    
    hint_level = min(request.hint_level - 1, len(hints) - 1)
    hint = hints[hint_level]
    
    # Track hint usage
    if student_id not in hint_usage_db:
        hint_usage_db[student_id] = {}
    
    if request.exercise_id not in hint_usage_db[student_id]:
        hint_usage_db[student_id][request.exercise_id] = 0
    
    hint_usage_db[student_id][request.exercise_id] += 1
    
    points_penalty = min(hint_level * 2, 5)
    
    return HintResponse(
        hint=hint,
        hint_level=hint_level + 1,
        remaining_hints=len(hints) - hint_level - 1,
        points_penalty=points_penalty
    )

@app.post("/api/validate-answer", response_model=ValidationResponse)
async def validate_answer(request: UserAnswerRequest, student_id: str = "default"):
    """Validate answer with detailed feedback"""
    if request.exercise_id not in exercises_db:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    exercise = exercises_db[request.exercise_id]
    
    similarity = calculate_similarity(request.user_answer, exercise["correct_answer"])
    is_correct = similarity >= 0.8
    
    base_points = exercise["points"]
    hint_penalty = 0
    
    if student_id in hint_usage_db and request.exercise_id in hint_usage_db[student_id]:
        hint_penalty = hint_usage_db[student_id][request.exercise_id] * 2
    
    if is_correct:
        points_earned = max(base_points - hint_penalty, base_points // 2)
    elif similarity >= 0.6:
        points_earned = max((base_points // 2) - hint_penalty, 0)
    else:
        points_earned = 0
    
    detailed_feedback = generate_detailed_feedback(
        request.user_answer,
        exercise["correct_answer"],
        similarity
    )
    
    if student_id not in progress_db:
        initialize_student_progress(student_id)
    
    progress = progress_db[student_id]
    progress["completed_exercises"] += 1
    progress["earned_points"] += points_earned
    
    if is_correct:
        progress["streak"] += 1
    else:
        progress["streak"] = 0
    
    if progress["completed_exercises"] > 0:
        progress["accuracy"] = (progress["earned_points"] / 
                               (progress["total_points"] / len(exercises_db) * progress["completed_exercises"])) * 100
    
    if progress["earned_points"] >= 80 and progress["accuracy"] >= 80:
        progress["current_level"] = "advanced"
    elif progress["earned_points"] >= 40 and progress["accuracy"] >= 70:
        progress["current_level"] = "intermediate"
    
    encouragement = get_encouragement(is_correct, similarity, progress["streak"])
    
    if is_correct:
        main_feedback = f"✓ Correct! {encouragement}"
    elif similarity >= 0.6:
        main_feedback = f"⚠ Partially correct. {encouragement}"
    else:
        main_feedback = f"✗ Incorrect. {encouragement}"
    
    return ValidationResponse(
        is_correct=is_correct,
        feedback=main_feedback,
        points_earned=points_earned,
        correct_answer=exercise["correct_answer"],
        explanation=exercise["explanation"],
        similarity_score=round(similarity, 2),
        detailed_feedback=detailed_feedback,
        encouragement=encouragement
    )

@app.get("/api/progress/{student_id}", response_model=ProgressResponse)
async def get_progress(student_id: str):
    """Get student progress"""
    if student_id not in progress_db:
        initialize_student_progress(student_id)
    
    return progress_db[student_id]

@app.delete("/api/progress/{student_id}")
async def reset_progress(student_id: str):
    """Reset student progress"""
    initialize_student_progress(student_id)
    if student_id in hint_usage_db:
        hint_usage_db[student_id] = {}
    return {"message": "Progress reset successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)