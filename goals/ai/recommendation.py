import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.cluster import KMeans
from goals.models import Goal


def recommend_goals_for_user(user, n_clusters=3, top_n=3):
    all_goals = Goal.objects.exclude(user=user)
    user_goals = Goal.objects.filter(user=user)

    if all_goals.count() < n_clusters:
        return []

    # Step 1: Create DataFrame from goal data
    df = pd.DataFrame(list(all_goals.values('id', 'priority', 'tags', 'title')))

    # Step 2: Encode priority
    le = LabelEncoder()
    df['priority_encoded'] = le.fit_transform(df['priority'])

    # Step 3: Vectorize tags
    vectorizer = CountVectorizer(tokenizer=lambda x: x.split(','))
    tag_matrix = vectorizer.fit_transform(df['tags'])
    tag_df = pd.DataFrame(tag_matrix.toarray(), columns=vectorizer.get_feature_names_out())

    # Step 4: Combine all features
    X = pd.concat([df[['priority_encoded']].reset_index(drop=True), tag_df.reset_index(drop=True)], axis=1)
    X.columns = X.columns.astype(str)  # Make sure all column names are strings

    # Step 5: Fit clustering model
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    df['cluster'] = kmeans.fit_predict(X)

    # Step 6: Handle user goals
    if not user_goals.exists():
        return []

    last_goal = user_goals.last()

    # Step 7: Encode user goal's priority
    if last_goal.priority not in le.classes_:
        le.classes_ = list(le.classes_) + [last_goal.priority]
    last_priority_encoded = le.transform([last_goal.priority])[0]

    # Step 8: Vectorize user tags
    last_tags_vector = vectorizer.transform([last_goal.tags]).toarray()
    user_tag_df = pd.DataFrame(last_tags_vector, columns=tag_df.columns)

    # Step 9: Combine into user feature
    user_feature = pd.concat([pd.DataFrame([[last_priority_encoded]], columns=['priority_encoded']), user_tag_df], axis=1)
    user_feature.columns = user_feature.columns.astype(str)
    user_feature = user_feature[X.columns]  # Match training feature order
    # Step 10: Predict and recommend
    cluster_pred = kmeans.predict(user_feature)[0]
    cluster_goals = df[df['cluster'] == cluster_pred]
    if cluster_goals.empty:
       return []
    recommended = cluster_goals.sample(n=min(top_n, len(cluster_goals)))
    # return list(recommended['title'])
    # each recommendation includes a reason
    recommendations_with_reason = []

    for index, row in recommended.iterrows():
        reason = f"Because you added '{last_goal.title}' with tags: {last_goal.tags}"
        recommendations_with_reason.append({
            'title': row['title'],
            'reason': reason
        })

    return recommendations_with_reason

