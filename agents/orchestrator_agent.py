import asyncio
import time
from typing import List, Dict
from dataclasses import dataclass
from services.gmail_service import GmailService
from services.ai_service import AIService
from agents.collection_agent import CollectionAgent, CollectionResult, NewsletterItem
from agents.segmentation_agent import SegmentationAgent, SegmentationResult, SegmentedContent, ContentCategory
from agents.reading_agent import ReadingAgent, ReadingResult, ArticleContent
from agents.bulletin_agent import BulletinAgent, BulletinResult, IntelligentBulletin, BulletinOutput
from agents.translator_agent import TranslatorAgent, TranslationResult
from utils.logger import get_logger

logger = get_logger(__name__)

@dataclass
class OrchestrationResult:
    """Resultado da orquestração completa do pipeline"""
    collection_result: CollectionResult
    segmentation_result: SegmentationResult
    reading_result: ReadingResult
    bulletin_result: BulletinResult
    translation_result: TranslationResult
    total_processing_time: float
    success: bool
    errors: List[str]

class OrchestratorAgent:
    """Agent responsável por orquestrar todos os outros agents"""
    
    def __init__(self):
        self.gmail_service = GmailService()
        self.ai_service = AIService()
        self.logger = get_logger(__name__)
        self.collection_agent = CollectionAgent(self.gmail_service, self.ai_service, self.logger)
        self.segmentation_agent = SegmentationAgent(self.ai_service, self.logger)
        self.reading_agent = ReadingAgent(self.ai_service, self.logger)
        self.bulletin_agent = BulletinAgent(self.ai_service, self.logger)
        self.translator_agent = TranslatorAgent(self.ai_service, self.logger)
        
    def run(self) -> OrchestrationResult:
        """Executa o pipeline completo de orquestração"""
        start_time = time.time()
        errors = []
        
        try:
            logger.info("🚀 Iniciando pipeline de orquestração...")
            
            # Fase 1: Coleta de newsletters
            logger.info("📧 Fase 1: Coleta de newsletters...")
            collection_result = self.collection_agent.collect_all_newsletters()
            logger.info(f"✅ Coleta concluída: {len(collection_result.relevant_newsletters)} newsletters coletadas")
            
            if not collection_result.relevant_newsletters:
                logger.warning("⚠️ Nenhuma newsletter coletada. Finalizando pipeline.")
                return OrchestrationResult(
                    collection_result=collection_result,
                    segmentation_result=SegmentationResult(
                        total_items_processed=0,
                        categories_found=0,
                        avg_confidence=0.0,
                        processing_time=0.0,
                        segmented_items=[],
                        errors=[]
                    ),
                    reading_result=ReadingResult(
                        total_articles_processed=0,
                        successful_reads=0,
                        failed_reads=0,
                        articles=[],
                        processing_time=0.0,
                        avg_reading_time=0.0,
                        errors=[]
                    ),
                    bulletin_result=BulletinResult(
                        bulletin=IntelligentBulletin(
                            executive_summary="",
                            segments={},
                            highlights=[],
                            metadata={}
                        ),
                        processing_time=0.0,
                        segments_processed=0,
                        items_processed=0,
                        success=False,
                        errors=["Nenhuma newsletter coletada"]
                    ),
                    translation_result=TranslationResult(
                        total_items_translated=0,
                        processing_time=0.0,
                        translated_items=[],
                        errors=[]
                    ),
                    total_processing_time=time.time() - start_time,
                    success=False,
                    errors=["Nenhuma newsletter coletada"]
                )
            
            # Fase 2: Segmentação de conteúdo
            logger.info("🧠 Fase 2: Segmentação de conteúdo...")
            all_articles = []
            for newsletter in collection_result.relevant_newsletters:
                if newsletter.extracted_articles:
                    all_articles.extend(newsletter.extracted_articles)
            
            if not all_articles:
                logger.warning("⚠️ Nenhum artigo extraído das newsletters. Finalizando pipeline.")
                return OrchestrationResult(
                    collection_result=collection_result,
                    segmentation_result=SegmentationResult(
                        total_items_processed=0,
                        categories_found=0,
                        avg_confidence=0.0,
                        processing_time=0.0,
                        segmented_items=[],
                        errors=[]
                    ),
                    reading_result=ReadingResult(
                        total_articles_processed=0,
                        successful_reads=0,
                        failed_reads=0,
                        articles=[],
                        processing_time=0.0,
                        avg_reading_time=0.0,
                        errors=[]
                    ),
                    bulletin_result=BulletinResult(
                        bulletin=IntelligentBulletin(
                            executive_summary="",
                            segments={},
                            highlights=[],
                            metadata={}
                        ),
                        processing_time=0.0,
                        segments_processed=0,
                        items_processed=0,
                        success=False,
                        errors=["Nenhum artigo extraído"]
                    ),
                    translation_result=TranslationResult(
                        total_items_translated=0,
                        processing_time=0.0,
                        translated_items=[],
                        errors=[]
                    ),
                    total_processing_time=time.time() - start_time,
                    success=False,
                    errors=["Nenhum artigo extraído"]
                )
            
            segmentation_dict = self.segmentation_agent.segment_content_intelligently(all_articles)
            
            # Converter o dicionário de segmentação em SegmentationResult
            total_items_processed = len(all_articles)
            categories_found = len(segmentation_dict)
            segmented_items = []
            
            # Calcular confiança média e criar lista de SegmentedContent
            total_confidence = 0.0
            confidence_count = 0
            
            for category, items in segmentation_dict.items():
                for item in items:
                    if isinstance(item, dict):
                        # Converter dict para SegmentedContent
                        segmented_item = SegmentedContent(
                            id=str(len(segmented_items) + 1),
                            title=item.get('title', ''),
                            content=item.get('subtitle', '') + ' ' + item.get('url', ''),
                            category=ContentCategory(category) if category in ['rh_gestao_pessoas', 'direito_corporativo', 'marketing_comunicacao_jornalismo'] else ContentCategory.RH_GESTAO_PESSOAS,
                            confidence_score=item.get('confidence', 0.0),
                            subcategories=[],
                            keywords=item.get('keywords', []),
                            sentiment=item.get('sentiment', 'neutral'),
                            relevance_score=item.get('confidence', 0.0)
                        )
                    else:
                        # Já é SegmentedContent
                        segmented_item = item
                    
                    segmented_items.append(segmented_item)
                    if hasattr(segmented_item, 'confidence_score'):
                        total_confidence += segmented_item.confidence_score
                        confidence_count += 1
            
            avg_confidence = total_confidence / confidence_count if confidence_count > 0 else 0.0
            
            segmentation_result = SegmentationResult(
                total_items_processed=total_items_processed,
                categories_found=categories_found,
                avg_confidence=avg_confidence,
                processing_time=0.0,  # Será calculado pelo agent
                segmented_items=segmented_items,
                errors=[]
            )
            
            logger.info(f"✅ Segmentação concluída: {categories_found} categorias encontradas")
            
            # Fase 3: Leitura de artigos selecionados
            logger.info("📖 Fase 3: Leitura de artigos selecionados...")
            
            # Coletar links dos artigos segmentados para leitura
            all_links = []
            for newsletter in collection_result.relevant_newsletters:
                if newsletter.extracted_articles:
                    for article in newsletter.extracted_articles:
                        url = article.get('url', '')
                        title = article.get('title', '')
                        
                        # Filtrar links válidos para leitura
                        if url and self._is_valid_reading_link(url, title):
                            all_links.append({
                                'url': url,
                                'title': title,
                                'category': 'general'  # Será categorizado pelo Reading Agent
                            })
            
            if not all_links:
                logger.warning("⚠️ Nenhum link válido encontrado para leitura.")
                reading_result = ReadingResult(
                    total_articles_processed=0,
                    successful_reads=0,
                    failed_reads=0,
                    articles=[],
                    processing_time=0.0,
                    avg_reading_time=0.0,
                    errors=["Nenhum link válido encontrado"]
                )
            else:
                reading_result = self.reading_agent.read_articles_completely(all_links)
                logger.info(f"✅ Leitura concluída: {reading_result.successful_reads}/{reading_result.total_articles_processed} artigos lidos")
            
            # Fase 4: Geração de boletim
            logger.info("📋 Fase 4: Geração de boletim...")
            
            # Preparar dados para o boletim
            bulletin_items = []
            for item in segmented_items:
                # Extrair URL do conteúdo se disponível
                content = item.content or ''
                url = ''
                if 'http' in content:
                    import re
                    url_match = re.search(r'https?://[^\s]+', content)
                    if url_match:
                        url = url_match.group(0)
                
                bulletin_items.append({
                    'title': item.title,
                    'content': content.replace(url, '').strip() if url else content,
                    'url': url,
                    'category': item.category.value,
                    'sentiment': item.sentiment,
                    'keywords': item.keywords,
                    'relevance': item.relevance_score
                })
            
            bulletin_result = self.bulletin_agent.generate_bulletin(bulletin_items)
            logger.info("✅ Geração de boletim concluída")
            
            # Fase 5: Tradução (opcional - apenas se necessário)
            logger.info("🌐 Fase 5: Tradução...")
            # Por enquanto, vamos pular a tradução até implementarmos corretamente
                                        # Por enquanto, vamos pular a tradução até implementarmos corretamente
            translation_result = TranslationResult(
                total_items=0,
                translated_items=0,
                skipped_items=0,
                failed_items=0,
                processing_time=0.0,
                translations=[],
                statistics={}
            )
            logger.info(f"✅ Tradução concluída: {translation_result.translated_items} itens traduzidos")
            
            # Log do resumo final
            self._log_summary(collection_result, segmentation_result, reading_result, bulletin_result, translation_result)
            
            total_time = time.time() - start_time
            logger.info(f"🎉 Pipeline concluído com sucesso em {total_time:.2f} segundos")
            
            return OrchestrationResult(
                collection_result=collection_result,
                segmentation_result=segmentation_result,
                reading_result=reading_result,
                bulletin_result=bulletin_result,
                translation_result=translation_result,
                total_processing_time=total_time,
                success=True,
                errors=errors
            )
            
        except Exception as e:
            error_msg = f"Erro no pipeline de orquestração: {str(e)}"
            logger.error(error_msg)
            errors.append(error_msg)
            
            total_time = time.time() - start_time
            return OrchestrationResult(
                collection_result=CollectionResult(
                    total_emails_processed=0,
                    relevant_newsletters=[],
                    processing_time=0.0,
                    success_rate=0.0,
                    errors=[error_msg]
                ),
                segmentation_result=SegmentationResult(
                    total_items_processed=0,
                    categories_found=0,
                    avg_confidence=0.0,
                    processing_time=0.0,
                    segmented_items=[],
                    errors=[error_msg]
                ),
                reading_result=ReadingResult(
                    total_articles_processed=0,
                    successful_reads=0,
                    failed_reads=0,
                    articles=[],
                    processing_time=0.0,
                    avg_reading_time=0.0,
                    errors=[error_msg]
                ),
                bulletin_result=BulletinResult(
                    bulletin=IntelligentBulletin(
                        executive_summary="",
                        segments={},
                        highlights=[],
                        metadata={}
                    ),
                    processing_time=0.0,
                    segments_processed=0,
                    items_processed=0,
                    success=False,
                    errors=[error_msg]
                ),
                translation_result=TranslationResult(
                    total_items=0,
                    translated_items=0,
                    skipped_items=0,
                    failed_items=0,
                    processing_time=0.0,
                    translations=[],
                    statistics={}
                ),
                total_processing_time=total_time,
                success=False,
                errors=errors
            )
    
    def _log_summary(self, collection_result: CollectionResult, segmentation_result: SegmentationResult, 
                    reading_result: ReadingResult, bulletin_result: BulletinResult, 
                    translation_result: TranslationResult):
        """Loga um resumo detalhado do pipeline"""
        logger.info("📊 RESUMO DO PIPELINE:")
        logger.info(f"  📧 Newsletters coletadas: {len(collection_result.relevant_newsletters)}")
        logger.info(f"  🧠 Categorias encontradas: {segmentation_result.categories_found}")
        logger.info(f"  📖 Artigos lidos: {reading_result.successful_reads}/{reading_result.total_articles_processed}")
        logger.info(f"  📋 Boletim gerado: {'✅' if bulletin_result.success else '❌'}")
        logger.info(f"  🌐 Itens traduzidos: {translation_result.translated_items}")
        
        if hasattr(collection_result, 'statistics') and collection_result.statistics:
            logger.info("  📈 Estatísticas de coleta:")
            for key, value in collection_result.statistics.items():
                logger.info(f"    - {key}: {value}")
    
    def _is_valid_reading_link(self, url: str, title: str) -> bool:
        """Verifica se um link é válido para leitura."""
        if not url or not title:
            return False
        
        # Filtrar links problemáticos
        skip_patterns = [
            'unsubscribe', 'subscribe', 'tracking', 'pixel',
            'facebook.com', 'twitter.com', 'linkedin.com', 'instagram.com',
            'youtube.com', 'tiktok.com', 'snapchat.com',
            'mailto:', 'tel:', 'javascript:', 'data:',
            '.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx',
            '.mp4', '.mp3', '.avi', '.mov', '.wav'
        ]
        
        url_lower = url.lower()
        title_lower = title.lower()
        
        for pattern in skip_patterns:
            if pattern in url_lower or pattern in title_lower:
                return False
        
        return True

if __name__ == "__main__":
    orchestrator = OrchestratorAgent()
    result = orchestrator.run()
    print(f"Pipeline executado com sucesso: {result.success}")
