import requests
from typing import Optional, List, Dict, Any

class APIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url
        self.token: Optional[str] = None
    
    def _get_headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    # ========== ОБЪЕКТЫ ==========
    
    def get_objects(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """Получить список объектов"""
        response = requests.get(
            f"{self.base_url}/api/objects/",
            params={"skip": skip, "limit": limit},
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def get_object(self, object_id: int) -> Dict[str, Any]:
        """Получить объект по ID"""
        response = requests.get(
            f"{self.base_url}/api/objects/{object_id}",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def create_object(self, obj_data: Dict[str, Any]) -> Dict[str, Any]:
        """Создать новый объект"""
        response = requests.post(
            f"{self.base_url}/api/objects/",
            json=obj_data,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def update_object(self, object_id: int, obj_data: Dict[str, Any]) -> Dict[str, Any]:
        """Обновить объект"""
        response = requests.put(
            f"{self.base_url}/api/objects/{object_id}",
            json=obj_data,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def delete_object(self, object_id: int) -> Dict[str, Any]:
        """Удалить объект"""
        response = requests.delete(
            f"{self.base_url}/api/objects/{object_id}",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    # ========== РАСЧЁТЫ ==========
    
    def get_object_total_cost(self, object_id: int) -> Dict[str, Any]:
        """Получить общую стоимость объекта"""
        response = requests.get(
            f"{self.base_url}/api/costs/object/{object_id}/total",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    # ========== ЗАДАЧИ ==========
    
    def get_tasks(self, object_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Получить список задач"""
        params = {}
        if object_id:
            params["object_id"] = object_id
        
        response = requests.get(
            f"{self.base_url}/api/tasks/",
            params=params,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def create_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Создать задачу"""
        response = requests.post(
            f"{self.base_url}/api/tasks/",
            json=task_data,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    # ========== РАБОТНИКИ ==========
    
    def get_workers(self) -> List[Dict[str, Any]]:
        """Получить список работников"""
        response = requests.get(
            f"{self.base_url}/api/workers/",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
        # ========== СТРУКТУРА ОБЪЕКТА ==========
    
    def get_object_structure(self, object_id: int):
        """Получить полную структуру объекта (разделы → подразделы → материалы/трудозатраты)"""
        response = requests.get(
            f"{self.base_url}/api/sections/object/{object_id}/structure",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
        # ========== МАТЕРИАЛЫ ==========
    
    def get_object_materials(self, object_id: int):
        """Получить все материалы объекта"""
        response = requests.get(
            f"{self.base_url}/api/materials/object/{object_id}",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def create_material(self, data: dict):
        """Добавить материал"""
        response = requests.post(
            f"{self.base_url}/api/materials/",
            json=data,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def update_material(self, material_id: int, data: dict):
        """Обновить материал"""
        response = requests.put(
            f"{self.base_url}/api/materials/{material_id}",
            json=data,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def delete_material(self, material_id: int):
        """Удалить материал"""
        response = requests.delete(
            f"{self.base_url}/api/materials/{material_id}",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    # ========== ТРУДОЗАТРАТЫ ==========
    
    def get_object_labor(self, object_id: int):
        """Получить все трудозатраты объекта"""
        response = requests.get(
            f"{self.base_url}/api/labor/object/{object_id}",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def create_labor(self, data: dict):
        """Добавить трудозатраты"""
        response = requests.post(
            f"{self.base_url}/api/labor/",
            json=data,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def update_labor(self, labor_id: int, data: dict):
        """Обновить трудозатраты"""
        response = requests.put(
            f"{self.base_url}/api/labor/{labor_id}",
            json=data,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def delete_labor(self, labor_id: int):
        """Удалить трудозатраты"""
        response = requests.delete(
            f"{self.base_url}/api/labor/{labor_id}",
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()
    
    def update_object(self, object_id: int, data: dict):
        """Обновить объект"""
        response = requests.put(
            f"{self.base_url}/api/objects/{object_id}",
            json=data,
            headers=self._get_headers()
        )
        response.raise_for_status()
        return response.json()