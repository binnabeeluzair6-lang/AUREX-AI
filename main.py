
from nicegui import ui
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote, urlparse, parse_qs, unquote

ui.page_title('AUREX AI | Think Beyond')

# ---------------- DESIGN ----------------

ui.add_head_html("""
<style>
body {
    background: #f6f7f9;
    color: #20242b;
    font-family: Arial, sans-serif;
}
.header {
    background: white;
    border-bottom: 1px solid #e5e7eb;
    padding: 15px 5%;
}
.logo {
    font-size: 25px;
    font-weight: 800;
    letter-spacing: 2px;
}
.hero-title {
    font-size: 55px;
    font-weight: 800;
    color: #20242b;
}
.silver-text {
    color: #9299a3;
}
.section-card {
    background: white;
    border: 1px solid #e4e7eb;
    border-radius: 18px;
    padding: 25px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.035);
}
.chat-user {
    background: #e9edf2;
    padding: 14px 18px;
    border-radius: 18px 18px 4px 18px;
    margin: 8px 0;
    max-width: 85%;
}
.chat-ai {
    background: white;
    border: 1px solid #e2e5e9;
    padding: 14px 18px;
    border-radius: 18px 18px 18px 4px;
    margin: 8px 0;
    max-width: 85%;
}
.feature-card {
    background: white;
    border: 1px solid #e4e7eb;
    border-radius: 16px;
    padding: 22px;
    width: 100%;
}
.creation-preview {
    background: #f8f9fb;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    padding: 20px;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    line-height: 1.8;
    width: 100%;
}
</style>
""")

# ---------------- SEARCH ----------------

def get_original_url(link):
    parsed = urlparse(link)

    if 'duckduckgo.com' in parsed.netloc:
        query = parse_qs(parsed.query)
        original = query.get('uddg', [''])[0]

        if original:
            return unquote(original)

    return link


def search_web():
    results_area.clear()
    query = search_input.value.strip()

    if not query:
        with results_area:
            ui.label('Please enter something to search.')
        return

    with results_area:
        ui.label('Searching...').classes('text-gray-500')

    try:
        url = 'https://lite.duckduckgo.com/lite/?q=' + quote(query)

        response = requests.get(
            url,
            headers={'User-Agent': 'Mozilla/5.0'},
            timeout=15
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.select('a.result-link')
        snippets = soup.select('.result-snippet')

        results = []
        seen = set()

        for index, link in enumerate(links):
            title = link.get_text(' ', strip=True)
            original_link = get_original_url(link.get('href', ''))

            if not title or not original_link.startswith('http'):
                continue

            parsed = urlparse(original_link)
            unique_url = parsed.netloc + parsed.path

            if unique_url in seen:
                continue

            seen.add(unique_url)

            description = ''

            if index < len(snippets):
                description = snippets[index].get_text(' ', strip=True)

            results.append({
                'title': title,
                'link': original_link,
                'description': description
            })

            if len(results) >= 10:
                break

        results_area.clear()

        with results_area:
            ui.label(
                f'{len(results)} results found for: {query}'
            ).classes('text-xl font-bold')

            if not results:
                ui.label('No results found. Try another search.')

            for result in results:
                with ui.card().classes('w-full'):
                    ui.link(
                        result['title'],
                        result['link'],
                        new_tab=True
                    ).classes('text-lg font-bold text-blue-700')

                    ui.label(
                        result['description']
                    ).classes('text-gray-600')

                    ui.label(
                        urlparse(result['link']).netloc
                    ).classes('text-xs text-gray-500')

    except Exception:
        results_area.clear()

        with results_area:
            ui.label(
                'Search could not be completed. Please try again.'
            ).classes('text-red-600')


# ---------------- CHAT ----------------

def add_message(sender, message):
    with chat_messages:
        if sender == 'user':
            with ui.row().classes('w-full justify-end'):
                ui.label(message).classes('chat-user')
        else:
            with ui.row().classes('w-full justify-start'):
                ui.label('✦').classes('text-gray-500 font-bold')
                ui.label(message).classes('chat-ai')


def send_message():
    message = chat_input.value.strip()

    if not message:
        return

    add_message('user', message)

    add_message(
        'ai',
        'Thank you for your message! AUREX AI is currently running '
        'in demo mode. Real AI intelligence will be connected '
        'in a future update.'
    )

    chat_input.value = ''


def clear_chat():
    chat_messages.clear()

    with chat_messages:
        with ui.row().classes('w-full justify-start'):
            ui.label(
                'Hello! Welcome to AUREX AI. How can I help you today?'
            ).classes('chat-ai')


# ---------------- CREATION STUDIO ----------------

def create_content():
    topic = creation_input.value.strip()
    style = creation_style.value

    if not topic:
        creation_status.set_text(
            'Please enter a topic before creating content.'
        )
        creation_status.classes('text-red-600')
        return

    if style == 'Social Media Post':

        output = (
            f'{topic}\n\n'
            f'Discover new possibilities and explore fresh ideas. '
            f'Stay curious, keep learning and think beyond limits.\n\n'
            f'#AUREXAI  #Innovation  #ThinkBeyond'
        )

    elif style == 'Blog Introduction':

        output = (
            f'Introduction: {topic}\n\n'
            f'In today’s rapidly changing world, {topic} is an '
            f'interesting subject worth exploring. In this article, '
            f'we will look at its key ideas, importance and possibilities.'
        )

    elif style == 'Story Idea':

        output = (
            f'Story Concept: {topic}\n\n'
            f'A new journey begins when an unexpected discovery about '
            f'{topic} changes everything. The main character must '
            f'explore new possibilities and make an important decision.'
        )

    else:

        output = (
            f'Creative Ideas for: {topic}\n\n'
            f'1. Explore the basic concept.\n'
            f'2. Discover three interesting possibilities.\n'
            f'3. Create a unique project around the topic.\n'
            f'4. Share your ideas with others.'
        )

    # Display output as normal text, not Markdown
    creation_output.set_text(output)

    creation_status.set_text(
        'Your content has been created successfully!'
    )

    creation_status.classes('text-green-700')


# ---------------- HEADER ----------------

with ui.row().classes(
    'header w-full items-center justify-between'
):
    ui.label('✦ AUREX AI').classes('logo')

    with ui.row().classes('items-center gap-4'):
        ui.link('HOME', '#home').classes('text-gray-700 font-bold')
        ui.link('SEARCH', '#search').classes('text-gray-700 font-bold')
        ui.link('ASSISTANT', '#assistant').classes('text-gray-700 font-bold')
        ui.link('CREATE', '#create').classes('text-gray-700 font-bold')
        ui.link('ABOUT', '#about').classes('text-gray-700 font-bold')


# ---------------- HOME ----------------

with ui.column().classes(
    'w-full items-center gap-4 py-20'
) as home:

    home.props('id=home')

    ui.label(
        'THE FUTURE OF INTELLIGENCE'
    ).classes('text-sm tracking-widest text-gray-500')

    ui.label('AUREX AI').classes('hero-title')

    ui.label(
        'Think Beyond.'
    ).classes('text-3xl font-bold silver-text')

    ui.label(
        'One Platform. Infinite Intelligence.'
    ).classes('text-lg text-gray-500')

    ui.label(
        'A smarter universe of search, creativity and intelligence.'
    ).classes('text-gray-500 text-center')

    ui.button(
        'DISCOVER AUREX AI',
        on_click=lambda: ui.run_javascript(
            "document.getElementById('search').scrollIntoView({behavior:'smooth'})"
        )
    ).classes('bg-gray-900 text-white px-8 py-3 mt-4')


# ---------------- FEATURES ----------------

with ui.column().classes(
    'w-full max-w-5xl mx-auto px-5 py-10'
):

    ui.label(
        'EXPLORE POSSIBILITIES'
    ).classes('text-3xl font-bold text-center w-full')

    with ui.grid(columns=3).classes('w-full gap-5'):

        with ui.card().classes('feature-card'):
            ui.label('✦ AI Search').classes('text-xl font-bold')
            ui.label('Explore information from across the web.')
            ui.link(
                'Explore Search',
                '#search'
            ).classes('text-blue-700')

        with ui.card().classes('feature-card'):
            ui.label('✦ AI Assistant').classes('text-xl font-bold')
            ui.label('An intelligent chat workspace.')
            ui.link(
                'Open Assistant',
                '#assistant'
            ).classes('text-blue-700')

        with ui.card().classes('feature-card'):
            ui.label('✦ AI Creation').classes('text-xl font-bold')
            ui.label('Explore creative writing tools.')
            ui.link(
                'Open Creation',
                '#create'
            ).classes('text-blue-700')


# ---------------- SEARCH SECTION ----------------

with ui.column().classes(
    'w-full max-w-4xl mx-auto px-5 py-10'
) as search_section:

    search_section.props('id=search')

    with ui.card().classes('section-card w-full'):

        ui.label(
            '✦ AI Search'
        ).classes('text-2xl font-bold')

        ui.label(
            'Explore information from across the web.'
        )

        with ui.row().classes('w-full items-center'):

            search_input = ui.input(
                placeholder='Search anything...'
            ).classes('flex-grow')

            ui.button(
                'Search',
                on_click=search_web
            ).classes('bg-gray-900 text-white px-6')

        results_area = ui.column().classes('w-full')


# ---------------- ASSISTANT SECTION ----------------

with ui.column().classes(
    'w-full max-w-4xl mx-auto px-5 py-10'
) as assistant:

    assistant.props('id=assistant')

    with ui.card().classes('section-card w-full'):

        with ui.row().classes(
            'w-full items-center justify-between'
        ):

            with ui.column().classes('gap-1'):

                ui.label(
                    '✦ AUREX AI Assistant'
                ).classes('text-2xl font-bold')

                ui.label(
                    'Your intelligent workspace'
                ).classes('text-gray-500')

            ui.button(
                'Clear Chat',
                on_click=clear_chat
            ).props('outline color=grey')

        ui.separator()

        chat_messages = ui.column().classes(
            'w-full min-h-64 gap-2'
        )

        with chat_messages:
            with ui.row().classes('w-full justify-start'):
                ui.label(
                    'Hello! Welcome to AUREX AI. How can I help you today?'
                ).classes('chat-ai')

        ui.separator()

        with ui.row().classes('w-full items-center'):

            chat_input = ui.input(
                placeholder='Message AUREX AI...'
            ).classes('flex-grow')

            chat_input.on(
                'keydown.enter',
                send_message
            )

            ui.button(
                'Send',
                on_click=send_message
            ).classes('bg-gray-900 text-white px-6')


# ---------------- CREATION STUDIO ----------------

with ui.column().classes(
    'w-full max-w-4xl mx-auto px-5 py-10'
) as creation:

    creation.props('id=create')

    with ui.card().classes('section-card w-full'):

        ui.label(
            '✦ AI Creation Studio'
        ).classes('text-2xl font-bold')

        ui.label(
            'Turn your ideas into creative drafts.'
        ).classes('text-gray-500')

        ui.label('Your Topic').classes('font-bold mt-3')

        creation_input = ui.textarea(
            placeholder='Enter your topic or idea...'
        ).classes('w-full')

        creation_style = ui.select(
            [
                'Social Media Post',
                'Blog Introduction',
                'Story Idea',
                'Creative Ideas'
            ],
            value='Social Media Post',
            label='Choose a creation type'
        ).classes('w-full')

        ui.button(
            '✦ Create Content',
            on_click=create_content
        ).classes('bg-gray-900 text-white px-8 py-3 mt-3')

        creation_status = ui.label(
            'Enter a topic and choose your creation type.'
        ).classes('text-gray-500 text-sm mt-2')

        ui.separator()

        ui.label(
            'Your Creation'
        ).classes('text-xl font-bold mt-3')

        creation_output = ui.label(
            'Your created content will appear here.'
        ).classes('creation-preview')


# ---------------- EXPLORE ----------------

with ui.column().classes(
    'w-full max-w-5xl mx-auto px-5 py-10'
):

    ui.label(
        'Explore AUREX'
    ).classes('text-3xl font-bold')

    with ui.grid(columns=2).classes('w-full gap-5'):

        with ui.card().classes('feature-card'):
            ui.label('Technology').classes('text-xl font-bold')
            ui.label(
                'Discover technology, innovation and digital ideas.'
            )

        with ui.card().classes('feature-card'):
            ui.label('Science').classes('text-xl font-bold')
            ui.label(
                'Explore science, research and discoveries.'
            )

        with ui.card().classes('feature-card'):
            ui.label('Education').classes('text-xl font-bold')
            ui.label(
                'Learn new concepts and expand your knowledge.'
            )

        with ui.card().classes('feature-card'):
            ui.label('Creativity').classes('text-xl font-bold')
            ui.label(
                'Explore writing, imagination and creative thinking.'
            )


# ---------------- ABOUT ----------------

with ui.column().classes(
    'w-full max-w-4xl mx-auto px-5 py-10'
) as about:

    about.props('id=about')

    with ui.card().classes('section-card w-full'):

        ui.label(
            'About AUREX AI'
        ).classes('text-2xl font-bold')

        ui.label(
            'AUREX AI is an emerging digital platform concept focused on '
            'bringing search, intelligent assistance and creativity '
            'together in one place.'
        ).classes('text-gray-600')

        ui.label(
            'Our Vision'
        ).classes('text-xl font-bold mt-4')

        ui.label(
            'To make digital exploration and creativity more accessible '
            'through a clean, modern and simple experience.'
        ).classes('text-gray-600')

        ui.label(
            'Think Beyond.'
        ).classes('text-2xl font-bold silver-text mt-4')


# ---------------- FOOTER ----------------

with ui.column().classes('w-full items-center py-12'):

    ui.label(
        '✦ AUREX AI'
    ).classes('text-2xl font-bold')

    ui.label(
        'Think Beyond.'
    ).classes('text-gray-500')

    ui.label(
        'One Platform. Infinite Intelligence.'
    ).classes('text-gray-500')

    ui.label(
        '© 2026 AUREX AI. All rights reserved.'
    ).classes('text-xs text-gray-400 mt-3')


# ---------------- RUN ----------------

ui.run(
    title='AUREX AI',
    port=8080,
    reload=True
)
