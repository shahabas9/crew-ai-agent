from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool, ScrapeWebsiteTool, DirectoryReadTool, FileWriterTool, FileReadTool
from dotenv import load_dotenv
from google_doc_utils import GoogleDocsManager

load_dotenv()

@CrewBase
class BlogCrew():
    """"Blog writing crew with Google Docs export"""
    
    agents_config = "config/agent.yaml"
    tasks_config = "config/task.yaml"
    
    def __init__(self):
        self.docs_manager = GoogleDocsManager()

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['research_agent'],
            tools=[SerperDevTool()],
            verbose=True
        )

    @agent
    def writer(self) -> Agent:
        return Agent(
            config=self.agents_config['writer_agent'],
            verbose=True
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'],
            agent=self.researcher()
        )

    @task
    def blog_task(self) -> Task:
        return Task(
            config=self.tasks_config['blog_task'],
            agent=self.writer(),
            output_file="blog_output.md"
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=[self.researcher(), self.writer()],
            tasks=[self.research_task(), self.blog_task()],
            process=Process.sequential,
            verbose=True
        )
    
    def save_to_google_docs(self, content, title, folder_id=None):
        """Save content to Google Docs"""
        try:
            doc_id = self.docs_manager.create_document(title, content, folder_id)
            print(f"✅ Blog successfully saved to Google Docs!")
            print(f"📄 Document URL: https://docs.google.com/document/d/{doc_id}/edit")
            return doc_id
        except Exception as e:
            print(f"❌ Error saving to Google Docs: {e}")
            return None

if __name__ == "__main__":
    blog_crew = BlogCrew()
    
    # Define your topic
    topic = "LLM vs RAG vs AI Agent vs Agentic AI"
    
    # Run the crew
    result = blog_crew.crew().kickoff(inputs={"topic": topic})
    
    # Extract the blog content - this depends on your CrewAI version
    # Try different ways to access the content
    try:
        # For newer versions of CrewAI
        blog_content = result.raw
    except AttributeError:
        try:
            # For other versions
            blog_content = result.output
        except AttributeError:
            # Fallback: convert to string
            blog_content = str(result)
    
    # Save to Google Docs
    blog_title = f"AI Blog: {topic}"
    folder_id = "1r33GlW-SeExj9eHjVRS9zC1-ZCG92U3U"  # Your folder ID
    
    blog_crew.save_to_google_docs(blog_content, blog_title, folder_id)