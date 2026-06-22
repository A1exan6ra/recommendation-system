import random
import numpy as np
from collections import defaultdict
from app.database import queries as db
from app.services.recommender import recommender


def evaluate_metrics(user_id: int, k: int = 10):
    from app.database import queries as db  # <-- добавить эту строку
    import random# ... остальной код
    """
    Оценивает качество рекомендаций для одного пользователя.
    Возвращает Precision@K, Recall@K, F1@K.
    """
    # 1. Получаем все треки пользователя
    user_tracks = db.get_user_all_tracks(user_id)
    if not user_tracks:
        return None
    
    user_track_ids = [t['track_id'] for t in user_tracks]
    
    # 2. Исключаем 20% треков как "тестовые" (ground truth)
    test_size = max(1, int(len(user_track_ids) * 0.2))
    test_track_ids = random.sample(user_track_ids, test_size)
    
    # 3. Остальные 80% — это "обучающие" данные
    train_track_ids = [tid for tid in user_track_ids if tid not in test_track_ids]
    
    # 4. Если треков мало, используем все как обучающие
    if len(train_track_ids) < 2:
        train_track_ids = user_track_ids
    
    # 5. Получаем рекомендации от системы (гибридные)
    recommendations = recommender.get_hybrid_recommendations(
        user_id=user_id,
        limit=k,
        exclude_user_tracks=True
    )
    
    # fallback: если нет рекомендаций — берём популярные
    if not recommendations:
        from app.database import queries as db
        popular = db.get_popular_tracks(k)
        recommendations = [
            {
                'track_id': row['track_id'],
                'title': row['title'],
                'artist': row['artist'],
                'hybrid_score': 0.0
            }
            for row in popular
        ]
    
    # 6. Считаем, сколько рекомендованных треков попали в test_track_ids
    recommended_ids = [rec['track_id'] for rec in recommendations]
    hits = len(set(recommended_ids) & set(test_track_ids))
    
    # 7. Вычисляем Precision@K и Recall@K
    precision = hits / len(recommended_ids) if recommended_ids else 0.0
    recall = hits / len(test_track_ids) if test_track_ids else 0.0
    
    # 8. Вычисляем F1@K
    if precision + recall > 0:
        f1 = 2 * (precision * recall) / (precision + recall)
    else:
        f1 = 0.0
    
    return {
        'precision': round(precision, 4),
        'recall': round(recall, 4),
        'f1': round(f1, 4),
        'test_tracks': len(test_track_ids),
        'hits': hits,
        'recommendations_count': len(recommended_ids)
    }


def evaluate_all_users(k: int = 10):
    """
    Оценивает качество рекомендаций для всех пользователей.
    """
    users = db.get_all_users()
    results = []
    
    for user in users:
        user_id = user['id']
        metrics = evaluate_metrics(user_id, k)
        if metrics:
            metrics['user_id'] = user_id
            metrics['username'] = user['username']
            results.append(metrics)
    
    if not results:
        print("❌ Нет данных для оценки")
        return
    
    # Средние значения
    avg_precision = np.mean([r['precision'] for r in results])
    avg_recall = np.mean([r['recall'] for r in results])
    avg_f1 = np.mean([r['f1'] for r in results])
    
    # Вывод результатов
    print("=" * 60)
    print("📊 ОЦЕНКА КАЧЕСТВА РЕКОМЕНДАЦИЙ")
    print("=" * 60)
    print(f"\n📌 Тестирование на {len(results)} пользователях")
    print(f"📌 K = {k} (количество рекомендаций)")
    print("\n📈 Результаты по пользователям:")
    print("-" * 60)
    
    for r in results:
        print(f"  {r['username']:12} | P: {r['precision']:.4f} | R: {r['recall']:.4f} | F1: {r['f1']:.4f} | Hits: {r['hits']}/{r['test_tracks']}")
    
    print("-" * 60)
    print(f"\n🏆 СРЕДНИЕ ЗНАЧЕНИЯ:")
    print(f"  Precision: {avg_precision:.4f}")
    print(f"  Recall:    {avg_recall:.4f}")
    print(f"  F1-мера:   {avg_f1:.4f}")
    print("=" * 60)
    
    return {
        'avg_precision': avg_precision,
        'avg_recall': avg_recall,
        'avg_f1': avg_f1,
        'users_count': len(results),
        'k': k
    }


def evaluate_hybrid_alpha(alpha_values: list = [0.0, 0.3, 0.5, 0.6, 0.7, 1.0]):
    """
    Сравнение разных значений alpha (веса гибридизации).
    """
    print("=" * 60)
    print("🔬 СРАВНЕНИЕ АЛФАВИТОВ (ПОДБОР ОПТИМАЛЬНОГО α)")
    print("=" * 60)
    
    results = []
    for alpha in alpha_values:
        # Временно меняем alpha в рекомендательной системе
        old_alpha = recommender.alpha
        recommender.alpha = alpha
        
        # Оцениваем
        result = evaluate_all_users(k=10)
        if result:
            results.append({
                'alpha': alpha,
                'f1': result['avg_f1'],
                'precision': result['avg_precision'],
                'recall': result['avg_recall']
            })
        
        # Возвращаем обратно
        recommender.alpha = old_alpha
    
    print("\n📊 Сравнение результатов:")
    print("-" * 60)
    print(f"{'α':>6} | {'Precision':>10} | {'Recall':>10} | {'F1-мера':>10}")
    print("-" * 60)
    for r in results:
        print(f"{r['alpha']:>6.1f} | {r['precision']:>10.4f} | {r['recall']:>10.4f} | {r['f1']:>10.4f}")
    print("-" * 60)
    
    # Находим лучшее
    best = max(results, key=lambda x: x['f1'])
    print(f"\n✅ Лучший α: {best['alpha']:.1f} (F1 = {best['f1']:.4f})")
    print("=" * 60)
    
    return results


if __name__ == "__main__":
    print("\n🚀 Запуск оценки качества рекомендаций\n")
    
    # 1. Основная оценка (α=0.6)
    result = evaluate_all_users(k=10)
    
    # 2. Сравнение разных α (по желанию)
    print("\n")
    compare = evaluate_hybrid_alpha([0.0, 0.3, 0.5, 0.6, 0.7, 1.0])