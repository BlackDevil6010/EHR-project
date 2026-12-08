from rest_framework import permissions

class IsDoctor(permissions.BasePermission):
    """Allows access only to authenticated, verified doctors."""
    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.role == 'doctor'):
            return False
        if not hasattr(user, 'doctor') or not user.doctor:
            return False
        return getattr(user.doctor, 'is_verified', False)

class IsPatient(permissions.BasePermission):
    """Allows access only to authenticated patients."""
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == 'patient' and hasattr(user, 'patient'))

class IsHospitalAdmin(permissions.BasePermission):
    """Allows access only to authenticated hospital administrators."""
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and (user.role in ['admin', 'hospital_admin'] or user.is_staff))

class IsDoctorOrPatient(permissions.BasePermission):
    """Allows access to verified doctors or authenticated patients."""
    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.role == 'patient' and hasattr(user, 'patient'):
            return True
        if user.role == 'doctor' and hasattr(user, 'doctor'):
            return getattr(user.doctor, 'is_verified', False)
        if user.is_staff or user.is_superuser:
            return True
        return False
