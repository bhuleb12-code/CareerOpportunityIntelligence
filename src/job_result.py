from models.job import Job


def format_job_result(job: Job) -> str:
    lines = []
    lines.append('=' * 60)
    lines.append(job.title.upper())
    lines.append(job.company)
    lines.append(f'{job.location}, {job.country}')
    lines.append('=' * 60)


    if job.match_score is not None:
        lines.append(f'Match score: {job.match_score:.0f}%')


    if job.match_reasons:
        lines.append('')
        lines.append('Why this job matches:')
        for reason in job.match_reasons:
            lines.append(f'- {reason}')


    if job.cover_letter:
        lines.append('')
        lines.append('Personalised cover letter:')
        lines.append(job.cover_letter)
    lines.append('')
    lines.append('-' * 60)


    if job.job_url:
        lines.append('APPLY / VIEW JOB')
        lines.append(job.job_url)

    if job.search_url:
        lines.append('SEARCH THIS JOB')
        lines.append(job.search_url)
    lines.append('-' * 60)
    lines.append(f'Source: {job.source}')
    return '\
'.join(lines)