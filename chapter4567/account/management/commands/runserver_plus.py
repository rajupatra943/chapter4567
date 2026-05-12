import os

from django_extensions.management.commands.runserver_plus import (
    Command as RunserverPlusCommand,
)
from werkzeug import serving


def is_running_from_reloader_with_fd():
    return (
        os.environ.get('WERKZEUG_RUN_MAIN') == 'true'
        and 'WERKZEUG_SERVER_FD' in os.environ
    )


class Command(RunserverPlusCommand):
    def inner_run(self, options):
        serving.run_simple.__globals__[
            'is_running_from_reloader'
        ] = is_running_from_reloader_with_fd
        return super().inner_run(options)
