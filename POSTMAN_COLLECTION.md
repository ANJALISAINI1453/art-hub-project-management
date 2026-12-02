# Postman / API Testing

FastAPI Swagger is available at `/docs`.

Suggested manual test sequence:
1. Register user A
2. Login user A and copy JWT
3. Create project as user A
4. Register user B
5. Add user B as a project member
6. Login as user B
7. Create a task as user B
8. Verify user B can update a task they created
9. Verify user B cannot update a task created by an unrelated user
10. Verify only the project owner can update/delete the project
11. Verify task deletion requires Todo + project owner
12. Verify completion requires an assignee and complete title/description
13. Verify search/filter/pagination
