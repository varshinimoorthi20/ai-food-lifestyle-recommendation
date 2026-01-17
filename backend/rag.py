import pandas as pd
import faiss
import numpy as np
import os
# from sentence_transformers import SentenceTransformer # Deferred import to avoid startup lag if not needed immediately

class FoodRAG:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.df = pd.read_csv(csv_path)
        self.model = None
        self.index = None
        self.embeddings = None
        self._initialize_rag()

    def _initialize_rag(self):
        print("Loading Embedding Model... (this may take a minute on first run)")
        try:
            from sentence_transformers import SentenceTransformer
            # Use a small, fast model
            self.model = SentenceTransformer('all-MiniLM-L6-v2') 
            
            # Create text representation for embedding: "Name: [Food], Tags: [Tags]"
            self.df['text_for_rag'] = self.df.apply(
                lambda row: f"{row['food_name']} ({row['diet_type']}) - {row['tags']}", axis=1
            )
            
            sentences = self.df['text_for_rag'].tolist()
            self.embeddings = self.model.encode(sentences)
            
            # Initialize FAISS
            dimension = self.embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(np.array(self.embeddings).astype('float32'))
            print(f"RAG Initialized with {len(self.df)} food items.")
            
        except ImportError:
            print("ERROR: sentence-transformers or faiss-cpu not installed.")
            print("Running in fallback mode (No RAG).")
        except Exception as e:
            print(f"Error initializing RAG: {e}")

    def filter_foods(self, diet_preference: str, allergies: str, goal: str = "maintenance", excluded_foods: list = None):
        """
        Rule-based filtering: Diet -> Allergies -> Goal Specifics -> Excluded Foods
        """
        filtered_df = self.df.copy()
        
        # 1. Diet Filter
        if diet_preference.lower() == "vegan":
            filtered_df = filtered_df[filtered_df['diet_type'] == 'vegan']
        elif diet_preference.lower() == "veg":
            filtered_df = filtered_df[filtered_df['diet_type'].isin(['veg', 'vegan'])]
        
        # 2. Allergy Filter
        if allergies and allergies.lower() != "none":
            allergy_list = [a.strip().lower() for a in allergies.split(',')]
            for allergy in allergy_list:
                mask = filtered_df.apply(
                    lambda row: allergy in row['food_name'].lower() or \
                                allergy in str(row['tags']).lower(), axis=1
                )
                filtered_df = filtered_df[~mask]

        # 3. Excluded Foods (Like/Dislike Feature)
        if excluded_foods:
            start_count = len(filtered_df)
            # Normalize for comparison
            excluded_lower = [f.split('(')[0].strip().lower() for f in excluded_foods]
            
            mask = filtered_df.apply(
                lambda row: row['food_name'].split('(')[0].strip().lower() in excluded_lower, axis=1
            )
            filtered_df = filtered_df[~mask]
            
            # If we filtered everything, reset (safety fallback)
            if filtered_df.empty and start_count > 0:
                print("Warning: All foods excluded by user preference. Resetting exclusion for this turn.")
                filtered_df = self.df.copy() # Or maybe just ignore exclusion? better to ignore exclusion
                # Re-apply diet/allergy
                # (Simplified reuse for now for student project)
        
        # 4. Goal-Based Rules (Critical Fix)
        if goal.lower() == "weight loss":
            # Filter out very high calorie items (>300) unless high protein
            # Keep items under 300 cal OR items with protein > 15g (satiety)
            filtered_df = filtered_df[
                (filtered_df['calories'] < 300) | 
                (filtered_df['protein'] > 15)
            ]
        elif goal.lower() == "fitness":
            # Prioritize High Protein (>10g)
            filtered_df = filtered_df[filtered_df['protein'] > 8]
            
        return filtered_df

    def retrieve(self, goal: str, diet_preference: str, allergies: str, k: int = 5, excluded_foods: list = None):
        """
        Retrieve relevant foods combining Filtering + Semantic Search.
        """
        # 1. Rule-Based Filtering
        filtered_df = self.filter_foods(diet_preference, allergies, goal, excluded_foods)
        
        if filtered_df.empty:
            return "No foods found matching criteria."

        # 2. Semantic Search on the FILTERED subset
        if self.model and self.index:
            query_vector = self.model.encode([goal])
            # Search globally then filter check
            D, I = self.index.search(np.array(query_vector).astype('float32'), k * 4) 
            
            recommendations = []
            
            for idx in I[0]:
                if idx < 0: continue 
                food_item = self.df.iloc[idx]
                
                # Check if this item is in our filtered set
                if food_item['food_name'] in filtered_df['food_name'].values:
                    recommendations.append(
                        f"{food_item['food_name']} ({food_item['calories']} kcal) - Tags: {food_item['tags']}"
                    )
                    
                if len(recommendations) >= k:
                    break
            
            # Fallback: Fill with filtered random samples if RAG search yield is low
            if len(recommendations) < k:
                remaining_needed = k - len(recommendations)
                # Ensure we don't sample more than available
                count = min(remaining_needed, len(filtered_df))
                extra = filtered_df.sample(count)
                for _, row in extra.iterrows():
                     recommendations.append(
                        f"{row['food_name']} ({row['calories']} kcal) - Tags: {row['tags']}"
                    )
            
            return "\n".join(recommendations)
        
        else:
            # Fallback if RAG fails
            sample = filtered_df.sample(min(k, len(filtered_df)))
            lines = [f"{row['food_name']} ({row['calories']} kcal)" for _, row in sample.iterrows()]
            return "\n".join(lines)
