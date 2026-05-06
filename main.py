import os
import sys
import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

# Загружаем API ключ
load_dotenv()

class TaskOptimizer:
    def __init__(self):
        """Инициализация оптимизатора задач"""
        self.client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.getenv("GROQ_API_KEY")
        )
        self.history = []  # Храним историю для контекста
        
    def optimize_task(self, user_input, optimization_mode="стандартная"):
        """
        Оптимизирует задачу пользователя
        
        Параметры:
        - user_input: исходная задача
        - optimization_mode: режим оптимизации (стандартная, максимальная, креативная)
        """
        
        # Системный промпт в зависимости от режима
        system_prompts = {
            "стандартная": "Ты помощник по оптимизации задач. Сделай задачу чёткой, конкретной и выполнимой. Убери лишнее, добавь структуру.",
            
            "максимальная": "Ты эксперт по повышению эффективности. Разбей задачу на конкретные шаги, добавь временные оценки, укажи приоритеты, предложи автоматизацию. Используй чек-листы и ключевые метрики.",
            
            "креативная": "Ты генератор нестандартных решений. Предложи 3 разных подхода к выполнению задачи, включая самые необычные. Добавь примеры и аналогии."
        }
        
        # Выбираем промпт или используем стандартный
        system_prompt = system_prompts.get(optimization_mode, system_prompts["стандартная"])
        
        # Оптимизирующий промпт
        optimization_prompt = f"""
ОПТИМИЗИРУЙ ЭТУ ЗАДАЧУ:
"{user_input}"

Твои действия:
1. Проанализируй исходную задачу
2. Сделай её более понятной и структурированной
3. Предложи конкретные шаги выполнения
4. Добавь советы по улучшению
5. Если нужно - разбей на подзадачи

Формат ответа:
**Оптимизированная задача:**
[чёткая формулировка]

**План действий:**
1. ...
2. ...

**Советы по выполнению:**
- ...

**Возможные улучшения:**
- ...
"""
        
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": optimization_prompt}
                ],
                model="llama-3.3-70b-versatile",
                temperature=0.7,  # Немного креативности
                max_tokens=1000
            )
            
            result = response.choices[0].message.content
            
            # Сохраняем в историю
            self.history.append({
                "timestamp": datetime.now().isoformat(),
                "original": user_input,
                "optimized": result,
                "mode": optimization_mode
            })
            
            return result
            
        except Exception as e:
            return f"❌ Ошибка при оптимизации: {e}"
    
    def save_history(self, filename="optimization_history.json"):
        """Сохраняет историю оптимизаций в файл"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            print(f"\n✅ История сохранена в {filename}")
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
    
    def show_history(self, limit=5):
        """Показывает последние оптимизации"""
        if not self.history:
            print("\n📭 История пуста")
            return
        
        print(f"\n📋 Последние {min(limit, len(self.history))} оптимизаций:")
        print("=" * 50)
        for i, item in enumerate(reversed(self.history[-limit:]), 1):
            print(f"\n{i}. [{item['timestamp'][:16]}] Режим: {item['mode']}")
            print(f"   Исходно: {item['original'][:60]}...")
            print(f"   Результат: {item['optimized'][:80]}...")

def print_help():
    """Выводит справку по командам"""
    print("\n" + "=" * 50)
    print("🤖 ОПТИМИЗАТОР ЗАДАЧ - Команды:")
    print("=" * 50)
    print("  - Введи любую задачу - я её оптимизирую")
    print("  - /mode [стандартная|максимальная|креативная] - сменить режим")
    print("  - /history - показать историю")
    print("  - /save - сохранить историю в файл")
    print("  - /help - показать эту справку")
    print("  - /exit или /quit - выйти")
    print("=" * 50 + "\n")

def main():
    """Главная функция"""
    print("\n" + "🎯" * 25)
    print("🤖 ОПТИМИЗАТОР РУТИННЫХ ЗАДАЧ")
    print("🎯" * 25)
    
    # Проверяем API ключ
    if not os.getenv("GROQ_API_KEY"):
        print("\n❌ ОШИБКА: API ключ не найден!")
        print("Создай файл .env и добавь туда: GROQ_API_KEY=твой_ключ")
        return
    
    # Создаём оптимизатор
    optimizer = TaskOptimizer()
    current_mode = "стандартная"
    
    print(f"\n✅ Готов к работе! Текущий режим: {current_mode}")
    print_help()
    
    while True:
        try:
            # Получаем ввод пользователя
            user_input = input("\n💬 Введи задачу или команду: ").strip()
            
            if not user_input:
                continue
            
            # Обрабатываем команды
            if user_input.lower() in ['/exit', '/quit', 'выход', 'exit']:
                print("\n👋 До свидания! Сохрани историю командой /save если нужно.")
                break
            
            elif user_input.lower() == '/help':
                print_help()
                continue
            
            elif user_input.lower() == '/history':
                optimizer.show_history()
                continue
            
            elif user_input.lower() == '/save':
                optimizer.save_history()
                continue
            
            elif user_input.lower().startswith('/mode'):
                parts = user_input.split()
                if len(parts) > 1 and parts[1] in ["стандартная", "максимальная", "креативная"]:
                    current_mode = parts[1]
                    print(f"\n✅ Режим изменён на: {current_mode}")
                else:
                    print("\n⚠️ Доступные режимы: стандартная, максимальная, креативная")
                continue
            
            # Если это не команда - оптимизируем задачу
            print(f"\n🔄 Оптимизирую задачу в режиме '{current_mode}'...")
            print("-" * 50)
            
            result = optimizer.optimize_task(user_input, current_mode)
            
            print("\n✨ РЕЗУЛЬТАТ ОПТИМИЗАЦИИ:")
            print(result)
            print("-" * 50)
            
            # Предлагаем сохранить
            print("\n💡 Советы:")
            print("  • Для смены режима используй /mode максимальная")
            print("  • Для сохранения истории используй /save")
            print("  • Можешь сразу задать следующую задачу")
            
        except KeyboardInterrupt:
            print("\n\n👋 Прервано пользователем. До скорого!")
            break
        except Exception as e:
            print(f"\n❌ Неожиданная ошибка: {e}")
            print("Попробуй ещё раз или напиши /help")

if __name__ == "__main__":
    main()