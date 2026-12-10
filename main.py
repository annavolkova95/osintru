#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OSINT Tool для исследования людей в России с использованием BrixHub API
Создано Анной Волковой (Anna Volkova)
"""

import requests
import json
from datetime import datetime

class BrixHubInvestigator:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://brixhub.to/api/v1"
        self.headers = {
            "X-API-Key": api_key,
            "Content-Type": "application/json"
        }
        
    def search_person(self, **kwargs):
        """Поиск человека в BrixHub"""
        # Параметры поиска
        params = {
            "flexible": True,
            "page": 1,
            "per_page": 10
        }
        
        # Добавляем предоставленные параметры
        for key, value in kwargs.items():
            if key in ["nom_famille", "prenom", "ville", "email", "telephone"]:
                params[key] = value
                
        try:
            response = requests.post(
                f"{self.base_url}/search",
                headers=self.headers,
                json=params,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 429:
                print("Ошибка: Слишком много запросов (rate limit)")
                return None
            else:
                print(f"Ошибка API BrixHub: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Ошибка при поиске: {e}")
            return None
    
    def lookup_email(self, email):
        """Поиск по email"""
        try:
            response = requests.get(
                f"{self.base_url}/lookup/email/{email}",
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Ошибка lookup email: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Ошибка при поиске email: {e}")
            return None
    
    def get_account_info(self):
        """Получение информации о счете"""
        try:
            response = requests.get(
                f"{self.base_url}/me",
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Ошибка получения информации о счете: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Ошибка при получении информации о счете: {e}")
            return None
    
    def create_account(self, email, password):
        """Создание нового аккаунта (если возможно)"""
        try:
            # В данном случае делаем запрос на регистрацию
            response = requests.post(
                f"{self.base_url}/register",
                headers=self.headers,
                json={
                    "email": email,
                    "password": password
                },
                timeout=30
            )
            
            if response.status_code == 201:
                print("✅ Аккаунт успешно создан!")
                return response.json()
            else:
                print(f"Ошибка создания аккаунта: {response.status_code}")
                # Попробуем получить данные о существующем аккаунте
                return self.get_account_info()
                
        except Exception as e:
            print(f"Ошибка при создании аккаунта: {e}")
            return None
    
    def analyze_results(self, search_results):
        """Анализ результатов для поиска семейных связей"""
        if not search_results or "data" not in search_results:
            return []
            
        family_connections = []
        
        # Извлекаем данные
        results = search_results["data"]["results"]
        
        for profile in results[:5]:  # Ограничиваем до 5 результатов
            connection_info = {
                'name': f"{profile.get('prenom', '')} {profile.get('nom_famille', '')}".strip(),
                'confidence': profile.get('_confidence', 0),
                'sources': profile.get('_sources', []),
                'location': profile.get('ville', ''),
                'age': self._calculate_age(profile.get('date_naissance')),
                'email': profile.get('email', ''),
                'phone': profile.get('telephone', '')
            }
            
            family_connections.append(connection_info)
            
        return family_connections
    
    def _calculate_age(self, birth_date_str):
        """Расчет возраста по дате рождения"""
        if not birth_date_str:
            return "Неизвестно"
        
        try:
            from datetime import datetime
            birth_year = int(birth_date_str.split('-')[0])
            current_year = datetime.now().year
            age = current_year - birth_year
            return f"{age} лет"
        except:
            return "Неизвестно"

def main():
    # Конфигурация с вашим API ключом
    API_KEY = "brixhub_apikey"
    
    print("🔍 OSINT Tool BRIXHUB для исследования людей в России")
    print("=" * 70)
    print("Создано Анной Волковой (Anna Volkova)")
    print("Использование API BrixHub с вашим персональным ключом")
    print("")
    
    investigator = BrixHubInvestigator(API_KEY)
    
    try:
        # Получаем информацию о счете
        account_info = investigator.get_account_info()
        if account_info and "data" in account_info:
            data = account_info["data"]
            print(f"📊 Информация о вашем аккаунте:")
            print(f"  План: {data.get('plan', 'Неизвестно')}")
            print(f"  Квота на день: {data.get('daily_used', 0)}/{data.get('daily_quota', 0)}")
        
        print("\nВыберите тип поиска:")
        print("1. Поиск по имени и фамилии")
        print("2. Поиск по email")
        print("3. Поиск по имени + городу")
        print("4. Создание нового аккаунта (если возможно)")
        
        choice = input("Ваш выбор (1-4): ").strip()
        
        if choice == "1":
            first_name = input("Имя: ").strip()
            last_name = input("Фамилия: ").strip()
            results = investigator.search_person(
                prenom=first_name,
                nom_famille=last_name
            )
            
        elif choice == "2":
            email = input("Email для поиска: ").strip()
            results = investigator.lookup_email(email)
            
        elif choice == "3":
            first_name = input("Имя: ").strip()
            last_name = input("Фамилия: ").strip()
            city = input("Город: ").strip()
            results = investigator.search_person(
                prenom=first_name,
                nom_famille=last_name,
                ville=city
            )
            
        elif choice == "4":
            new_email = input("Новый email для создания аккаунта: ").strip()
            new_password = input("Пароль для нового аккаунта: ").strip()
            results = investigator.create_account(new_email, new_password)
            print("\nСоздание аккаунта завершено!")
            return
            
        else:
            print("Неверный выбор")
            return
        
        # Отображаем результаты
        if results:
            print("\n" + "=" * 80)
            print("РЕЗУЛЬТАТЫ ПОИСКА")
            print("=" * 80)
            
            if "data" in results and "results" in results["data"]:
                results_data = results["data"]["results"]
                
                if not results_data:
                    print("Результаты не найдены.")
                else:
                    print(f"Найдено {len(results_data)} результатов:")
                    print("")
                    
                    for i, profile in enumerate(results_data[:3], 1):  # Ограничиваем до 3
                        print(f"🔍 Результат #{i}")
                        
                        name = f"{profile.get('prenom', '')} {profile.get('nom_famille', '')}".strip()
                        if name:
                            print(f"  Имя: {name}")
                            
                        age = profile.get('date_naissance')
                        if age:
                            print(f"  Дата рождения: {age}")
                            
                        phone = profile.get('telephone')
                        if phone:
                            print(f"  Телефон: {phone}")
                            
                        email = profile.get('email')
                        if email:
                            print(f"  Email: {email}")
                            
                        location = profile.get('ville')
                        if location:
                            print(f"  Город: {location}")
                            
                        confidence = profile.get('_confidence', 0)
                        if confidence:
                            print(f"  Уверенность: {confidence}%")
                            
                        sources = profile.get('_sources', [])
                        if sources:
                            print(f"  Источники: {', '.join(sources[:3])}")  # Ограничиваем до 3
                            
                        print("")
                        
            elif "data" in results and "results" not in results["data"]:
                # Это результат lookup email
                data = results["data"]
                if "results" in data:
                    print("Результаты для этого email:")
                    for i, result in enumerate(data["results"], 1):
                        print(f"  Результат #{i}")
                        for key, value in result.items():
                            if not key.startswith('_'):
                                print(f"    {key}: {value}")
                        print("")
                        
        else:
            print("❌ Нет результатов или ошибка поиска")
            
    except KeyboardInterrupt:
        print("\n\nОперация прервана пользователем")
    except Exception as e:
        print(f"❌ Ошибка при исследовании: {e}")

if __name__ == "__main__":
    main()