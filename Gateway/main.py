from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
import httpx
from typing import Dict
import time
import logging
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\n" + "="*50)
    print("School Management API Gateway starting...")
    print(f"Available services: {list(SERVICES.keys())}")
    print("="*50 + "\n")
    yield
    print("\n" + "="*50)
    print("API Gateway shutting down...")
    print("="*50 + "\n")

app = FastAPI(
    title="School Management API Gateway", 
    version="1.0.0",
    lifespan=lifespan
)

# All 6 microservices
SERVICES: Dict[str, str] = {
    "student": "http://localhost:8001",
    "teacher": "http://localhost:8002", 
    "course": "http://localhost:8003",
    "classroom": "http://localhost:8004",
    "attendance": "http://localhost:8005",
    "exam": "http://localhost:8006"
}

async def forward_request(service: str, path: str, method: str, **kwargs):
    if service not in SERVICES:
        raise HTTPException(status_code=404, detail=f"Service '{service}' not found")

    url = f"{SERVICES[service]}{path}"
    print(f"Forwarding {method} request to: {url}")

    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(method, url, timeout=10.0, **kwargs)
            
            if response.status_code >= 400:
                error_content = {"error": "Downstream Service Error"}
                try:
                    error_content["detail"] = response.json()
                except:
                    error_content["detail"] = response.text
                return JSONResponse(status_code=response.status_code, content=error_content)

            content = None
            if response.text:
                try:
                    content = response.json()
                except:
                    content = {"message": response.text}
                    
            return JSONResponse(content=content, status_code=response.status_code)
            
        except httpx.ConnectError:
            raise HTTPException(status_code=503, detail=f"Service {service} is offline")
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail=f"Service {service} timed out")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# Logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    print(f"{request.method} {request.url.path} | Status: {response.status_code} | Time: {process_time:.2f}ms")
    return response

@app.get("/")
async def read_root():
    return {
        "message": "School Management API Gateway is running",
        "version": "1.0.0",
        "available_services": list(SERVICES.keys()),
        "documentation": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "services_configured": list(SERVICES.keys())}

# ========== Student Service Routes ==========
@app.get("/gateway/students")
async def get_all_students():
    return await forward_request("student", "/students", "GET")

@app.get("/gateway/students/{student_id}")
async def get_student(student_id: int):
    return await forward_request("student", f"/students/{student_id}", "GET")

@app.post("/gateway/students")
async def create_student(request: Request):
    body = await request.json()
    return await forward_request("student", "/students", "POST", json=body)

@app.put("/gateway/students/{student_id}")
async def update_student(student_id: int, request: Request):
    body = await request.json()
    return await forward_request("student", f"/students/{student_id}", "PUT", json=body)

@app.delete("/gateway/students/{student_id}")
async def delete_student(student_id: int):
    return await forward_request("student", f"/students/{student_id}", "DELETE")

# ========== Teacher Service Routes ==========
@app.get("/gateway/teachers")
async def get_all_teachers():
    return await forward_request("teacher", "/teachers", "GET")

@app.get("/gateway/teachers/{teacher_id}")
async def get_teacher(teacher_id: int):
    return await forward_request("teacher", f"/teachers/{teacher_id}", "GET")

@app.post("/gateway/teachers")
async def create_teacher(request: Request):
    body = await request.json()
    return await forward_request("teacher", "/teachers", "POST", json=body)

@app.put("/gateway/teachers/{teacher_id}")
async def update_teacher(teacher_id: int, request: Request):
    body = await request.json()
    return await forward_request("teacher", f"/teachers/{teacher_id}", "PUT", json=body)

@app.delete("/gateway/teachers/{teacher_id}")
async def delete_teacher(teacher_id: int):
    return await forward_request("teacher", f"/teachers/{teacher_id}", "DELETE")

# ========== Course Service Routes ==========
@app.get("/gateway/courses")
async def get_all_courses():
    return await forward_request("course", "/courses", "GET")

@app.get("/gateway/courses/{course_id}")
async def get_course(course_id: int):
    return await forward_request("course", f"/courses/{course_id}", "GET")

@app.post("/gateway/courses")
async def create_course(request: Request):
    body = await request.json()
    return await forward_request("course", "/courses", "POST", json=body)

@app.put("/gateway/courses/{course_id}")
async def update_course(course_id: int, request: Request):
    body = await request.json()
    return await forward_request("course", f"/courses/{course_id}", "PUT", json=body)

@app.delete("/gateway/courses/{course_id}")
async def delete_course(course_id: int):
    return await forward_request("course", f"/courses/{course_id}", "DELETE")

# ========== Classroom Service Routes ==========
@app.get("/gateway/classrooms")
async def get_all_classrooms():
    return await forward_request("classroom", "/classrooms", "GET")

@app.get("/gateway/classrooms/{classroom_id}")
async def get_classroom(classroom_id: int):
    return await forward_request("classroom", f"/classrooms/{classroom_id}", "GET")

@app.get("/gateway/classrooms/building/{building}")
async def get_classrooms_by_building(building: str):
    return await forward_request("classroom", f"/classrooms/building/{building}", "GET")

@app.post("/gateway/classrooms")
async def create_classroom(request: Request):
    body = await request.json()
    return await forward_request("classroom", "/classrooms", "POST", json=body)

@app.put("/gateway/classrooms/{classroom_id}")
async def update_classroom(classroom_id: int, request: Request):
    body = await request.json()
    return await forward_request("classroom", f"/classrooms/{classroom_id}", "PUT", json=body)

@app.delete("/gateway/classrooms/{classroom_id}")
async def delete_classroom(classroom_id: int):
    return await forward_request("classroom", f"/classrooms/{classroom_id}", "DELETE")

# ========== Attendance Service Routes ==========
@app.get("/gateway/attendance")
async def get_all_attendance():
    return await forward_request("attendance", "/attendance", "GET")

@app.get("/gateway/attendance/{attendance_id}")
async def get_attendance(attendance_id: int):
    return await forward_request("attendance", f"/attendance/{attendance_id}", "GET")

@app.get("/gateway/attendance/student/{student_id}")
async def get_attendance_by_student(student_id: int):
    return await forward_request("attendance", f"/attendance/student/{student_id}", "GET")

@app.get("/gateway/attendance/course/{course_id}")
async def get_attendance_by_course(course_id: int):
    return await forward_request("attendance", f"/attendance/course/{course_id}", "GET")

@app.get("/gateway/attendance/date/{attendance_date}")
async def get_attendance_by_date(attendance_date: str):
    return await forward_request("attendance", f"/attendance/date/{attendance_date}", "GET")

@app.get("/gateway/attendance/statistics/{student_id}")
async def get_attendance_statistics(student_id: int):
    return await forward_request("attendance", f"/attendance/statistics/{student_id}", "GET")

@app.post("/gateway/attendance")
async def mark_attendance(request: Request):
    body = await request.json()
    return await forward_request("attendance", "/attendance", "POST", json=body)

@app.post("/gateway/attendance/bulk")
async def mark_bulk_attendance(request: Request):
    body = await request.json()
    return await forward_request("attendance", "/attendance/bulk", "POST", json=body)

@app.put("/gateway/attendance/{attendance_id}")
async def update_attendance(attendance_id: int, request: Request):
    body = await request.json()
    return await forward_request("attendance", f"/attendance/{attendance_id}", "PUT", json=body)

@app.delete("/gateway/attendance/{attendance_id}")
async def delete_attendance(attendance_id: int):
    return await forward_request("attendance", f"/attendance/{attendance_id}", "DELETE")

# ========== Exam Service Routes ==========
@app.get("/gateway/exams")
async def get_all_exams():
    return await forward_request("exam", "/exams", "GET")

@app.get("/gateway/exams/{exam_id}")
async def get_exam(exam_id: int):
    return await forward_request("exam", f"/exams/{exam_id}", "GET")

@app.get("/gateway/exams/course/{course_id}")
async def get_exams_by_course(course_id: int):
    return await forward_request("exam", f"/exams/course/{course_id}", "GET")

@app.post("/gateway/exams")
async def create_exam(request: Request):
    body = await request.json()
    return await forward_request("exam", "/exams", "POST", json=body)

@app.put("/gateway/exams/{exam_id}")
async def update_exam(exam_id: int, request: Request):
    body = await request.json()
    return await forward_request("exam", f"/exams/{exam_id}", "PUT", json=body)

@app.delete("/gateway/exams/{exam_id}")
async def delete_exam(exam_id: int):
    return await forward_request("exam", f"/exams/{exam_id}", "DELETE")

# Exam Results routes
@app.get("/gateway/results")
async def get_all_results():
    return await forward_request("exam", "/results", "GET")

@app.get("/gateway/results/{result_id}")
async def get_result(result_id: int):
    return await forward_request("exam", f"/results/{result_id}", "GET")

@app.get("/gateway/results/exam/{exam_id}")
async def get_results_by_exam(exam_id: int):
    return await forward_request("exam", f"/results/exam/{exam_id}", "GET")

@app.get("/gateway/results/student/{student_id}")
async def get_results_by_student(student_id: int):
    return await forward_request("exam", f"/results/student/{student_id}", "GET")

@app.get("/gateway/results/student/{student_id}/summary")
async def get_student_summary(student_id: int):
    return await forward_request("exam", f"/results/student/{student_id}/summary", "GET")

@app.post("/gateway/results")
async def create_result(request: Request):
    body = await request.json()
    return await forward_request("exam", "/results", "POST", json=body)

@app.put("/gateway/results/{result_id}")
async def update_result(result_id: int, request: Request):
    body = await request.json()
    return await forward_request("exam", f"/results/{result_id}", "PUT", json=body)

@app.delete("/gateway/results/{result_id}")
async def delete_result(result_id: int):
    return await forward_request("exam", f"/results/{result_id}", "DELETE")

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("Starting School Management API Gateway")
    print("="*60)
    print("Available services:")
    for service, url in SERVICES.items():
        print(f"  - {service.capitalize()}: {url}")
    print("\nGateway: http://localhost:8000")
    print("Docs: http://localhost:8000/docs")
    print("="*60 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)