#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <errno.h>
#include <signal.h>
#include <sys/types.h>
#include <sys/wait.h>

int main(void)
{
    void sigint_handler(int sig);
    int pipefds[2];
    int pid;
    char s[200];
    char buffer[200];

    if (pipe(pipefds) == -1)
    {
        perror("pipe");
        exit(EXIT_FAILURE);
    }

    if (signal(SIGINT, sigint_handler) == SIG_ERR)
    {
        perror("signal");
        exit(1);
    }

    switch (pid = fork())
    {
        case 0:
            close(pipefds[1]);
            if (read(pipefds[0], buffer, 200) > 0)
            {
                printf("Child process (PID=%d, PPID=%d) received: %s\n",
                       getpid(), getppid(), buffer);
            }
            else
            {
                printf("Child process (PID=%d, PPID=%d): no message received.\n",
                       getpid(), getppid());
            }
            close(pipefds[0]);
 	    exit(EXIT_SUCCESS);

        default:
            close(pipefds[0]);
            printf("Parent process: PID=%d\n", getpid());
            printf("Enter a message:\n");

            if (fgets(s, 200, stdin) == NULL)
            {
                printf("No message.\n");
            }
            else
            {
                write(pipefds[1], s, strlen(s) + 1);
                printf("Parent process sent message to child.\n");
            }
            close(pipefds[1]);
            wait(NULL);
            printf("Parent process: child done.\n");
            break;

        case -1:
            perror("fork");
            exit(1);
    }   
    exit(0);
}

void sigint_handler(int sig)
{
    printf("\nInterrupted (Ctrl + C)! [PID=%d]\n", getpid());
}
