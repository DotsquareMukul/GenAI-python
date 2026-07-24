from fastapi import APIRouter, HTTPException
from langchain_core.documents import Document
from services.vector_service import text_splitter,vector_db

from services.youtubeTranscript import get_youtube_transcript,get_video_info
from schemas.youtube import (
    TranscriptRequest,
    TranscriptResponse,
)

router = APIRouter(
    prefix="/youtube",
    tags=["YouTube"],
)


@router.post(
    "/transcript",
    response_model=TranscriptResponse,
)
async def get_transcript(request: TranscriptRequest):

    try:
        video_info =get_video_info(
            request.url
        )

        transcript = get_youtube_transcript(
            video_info['video_id']  
        )
        print(transcript)
        document = Document(
            page_content=transcript,
            metadata={
                "source": video_info['title'] ,
                "video_id": video_info["video_id"],
                "type": "youtube_transcript"
            }
        )
        chunks = text_splitter.split_documents([document])
       
        
        ids= vector_db.add_documents(chunks)

        
        return TranscriptResponse(
            video_name=video_info["title"],
            message="youtube_transcript succesfully store",
            documnet_store=len(ids)
        )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )