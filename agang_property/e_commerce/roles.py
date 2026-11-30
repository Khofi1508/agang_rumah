APP_ADMIN_GROUP = 'Admin Agang'


def is_app_admin(user):
    return (
        user.is_authenticated
        and user.groups.filter(name=APP_ADMIN_GROUP).exists()
    )
